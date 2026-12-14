"""Refresh the graphify graph of Modding Stuff/tools in one command (graph lives in <repo>/graphify-out/).

python -X utf8 "Modding Stuff/tools/capped.py" --mb 3072 -- python -X utf8 "Modding Stuff/tools/graphify_update.py"
    [--prune-only]   skip the file scan: only drop guessed links + re-cluster + report the graph as it is
    [--no-html]      skip rebuilding graph.html
    [--force]        allow graph.json to shrink (needed when files were deleted and the graph got smaller)

Steps (code-only corpus, so no tokens are spent):
  1. find files changed / deleted since the last run (graphify manifest)
  2. AST-extract the changed code files
  3. merge them into graph.json, pruning deleted files
  4. DROP GUESSED CROSS-FILE LINKS: graphify marks a bare name passed as a value (`stdout=log`, `key=crit`,
     `"Log": log`) as an INFERRED `indirect_call` to any function of that name anywhere in the corpus. Across files
     these are name clashes (2026-12-11 trace: super_re_dll.py's file handle `log` -> vgsim Game.log, which made
     run_ghidra() look like a top bridge). Same-file ones are kept. A few real cross-file links go too (e.g.
     bt16_mirror.py swapping in interp.condition / interp.effect) - accepted by the user 2026-12-11.
  5. re-cluster; a group keeps its old name when >= 50% of its members are the same, else it is named after its
     most connected node; write GRAPH_REPORT.md, .graphify_labels.json (+ .sig), graph.json
  6. save the manifest + cost.json (update runs only), 7. rebuild graph.html

Changed docs / papers / images need an LLM pass this script does not do: it stops and says to use /graphify --update.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "graphify-out"
GUESS_RELATION = "indirect_call"


def scan_root():
    p = OUT / ".graphify_root"
    if p.exists():
        return p.read_text(encoding="utf-8-sig").strip()
    return str(REPO / "Modding Stuff" / "tools")


def as_extraction(raw):
    return {"nodes": raw["nodes"], "edges": raw.get("links", raw.get("edges", [])),
            "hyperedges": raw.get("hyperedges", []), "input_tokens": 0, "output_tokens": 0}


def drop_guessed_cross_file(extraction):
    """Remove INFERRED indirect_call edges whose two ends sit in different files. Returns how many went."""
    src_of = {n["id"]: n.get("source_file") for n in extraction["nodes"]}
    keep, dropped = [], 0
    for e in extraction["edges"]:
        if (e.get("relation") == GUESS_RELATION and e.get("confidence") == "INFERRED"
                and src_of.get(e["source"]) != src_of.get(e["target"])):
            dropped += 1
            continue
        keep.append(e)
    extraction["edges"] = keep
    return dropped


def incremental_merge(root, old_raw):
    """Steps 1-3. Returns (merged extraction, incremental result, this run's extraction) or None if nothing changed."""
    from graphify.detect import detect_incremental
    from graphify.extract import collect_files, extract
    from graphify.build import build_merge

    inc = detect_incremental(Path(root))
    new_files = inc.get("new_files", {})
    deleted = list(inc.get("deleted_files", []))
    non_code = {k: len(v) for k, v in new_files.items() if k != "code" and v}
    if non_code:
        sys.exit(f"changed non-code files {non_code}: they need the LLM pass - run /graphify --update instead")
    changed = new_files.get("code", [])
    print(f"[scan] {len(changed)} changed code file(s), {len(deleted)} deleted")
    if not changed and not deleted:
        return None

    code_files = []
    for f in changed:
        code_files.extend(collect_files(Path(f)) if Path(f).is_dir() else [Path(f)])
    ast = extract(code_files, cache_root=Path(root), max_workers=4) if code_files else {"nodes": [], "edges": []}
    print(f"[ast] {len(ast['nodes'])} nodes, {len(ast['edges'])} edges")
    fresh = {"nodes": ast["nodes"], "edges": ast["edges"], "hyperedges": [], "input_tokens": 0, "output_tokens": 0}

    G = build_merge([fresh], graph_path=str(OUT / "graph.json"), prune_sources=deleted or None, root=root,
                    directed=bool(old_raw.get("directed", False)))
    merged = {
        "nodes": [{"id": n, **d} for n, d in G.nodes(data=True)],
        "edges": [{**{k: v for k, v in d.items() if k not in ("_src", "_tgt", "source", "target")},
                   "source": d.get("_src", u), "target": d.get("_tgt", v)} for u, v, d in G.edges(data=True)],
        "hyperedges": list(G.graph.get("hyperedges", [])), "input_tokens": 0, "output_tokens": 0,
    }
    print(f"[merge] {len(merged['nodes'])} nodes, {len(merged['edges'])} edges")
    return merged, inc, fresh


def recluster_and_write(extraction, old_raw, root, detection, force):
    """Step 5. Returns the built graph."""
    from graphify.build import build_from_json
    from graphify.cluster import (cluster, score_all, remap_communities_to_previous, label_communities_by_hub,
                                  community_member_sigs)
    from graphify.analyze import god_nodes, surprising_connections, suggest_questions
    from graphify.report import generate
    from graphify.export import to_json
    from graphify.diagnostics import diagnose_extraction

    directed = bool(old_raw.get("directed", False))
    G = build_from_json(extraction, root=root, directed=directed)
    if G.number_of_nodes() == 0:
        sys.exit("ERROR: graph is empty - nothing written")
    prev = {n["id"]: n["community"] for n in old_raw["nodes"] if n.get("community") is not None}
    communities = remap_communities_to_previous(cluster(G), prev) if prev else cluster(G)
    cohesion = score_all(G, communities)
    gods = god_nodes(G)
    surprises = surprising_connections(G, communities)

    lp = OUT / ".graphify_labels.json"
    old_labels = {int(k): v for k, v in json.loads(lp.read_text(encoding="utf-8")).items()} if lp.exists() else {}
    old_members = {}
    for nid, c in prev.items():
        old_members.setdefault(c, set()).add(nid)
    hub = label_communities_by_hub(G, communities)
    labels, kept = {}, 0
    for cid, members in communities.items():
        om, nm = old_members.get(cid, set()), set(members)
        share = len(om & nm) / max(len(om), len(nm)) if om else 0.0
        old = old_labels.get(cid, "")
        if old and share >= 0.5 and not old.startswith("Community "):
            labels[cid] = old
            kept += 1
        else:
            labels[cid] = hub[cid]
    print(f"[cluster] {len(communities)} groups: {kept} kept their name, {len(communities) - kept} named by hub")

    questions = suggest_questions(G, communities, labels)
    if not to_json(G, communities, str(OUT / "graph.json"), force=force, community_labels=labels):
        sys.exit("ERROR: graph.json would shrink (#479) - nothing written. Re-run with --force if files were deleted.")
    report = generate(G, communities, cohesion, labels, gods, surprises, detection, {"input": 0, "output": 0},
                      root, suggested_questions=questions)
    (OUT / "GRAPH_REPORT.md").write_text(report, encoding="utf-8")
    lp.write_text(json.dumps({str(k): v for k, v in labels.items()}, ensure_ascii=False), encoding="utf-8")
    (OUT / ".graphify_labels.json.sig").write_text(
        json.dumps({str(k): v for k, v in community_member_sigs(communities).items()}), encoding="utf-8")
    print(f"[write] {G.number_of_nodes()} nodes, {G.number_of_edges()} edges, {len(communities)} groups")

    s = diagnose_extraction(extraction, directed=directed, root=root)
    flags = [f"{s[k]} {k}" for k in ("dangling_endpoint_edges", "missing_endpoint_edges", "self_loop_edges",
                                     "directed_same_endpoint_collapsed_edges",
                                     "undirected_same_endpoint_collapsed_edges") if s.get(k, 0)]
    print("[health] WARNING: " + "; ".join(flags) if flags else "[health] OK")
    return G


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--prune-only", action="store_true")
    ap.add_argument("--no-html", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    import os
    os.chdir(REPO)  # graphify's default manifest / cache paths are relative to graphify-out/ here
    root = scan_root()
    old_raw = json.loads((OUT / "graph.json").read_text(encoding="utf-8"))

    inc = fresh = None
    if a.prune_only:
        extraction = as_extraction(old_raw)
        detection = {"files": {}, "total_files": 0, "total_words": 0}
    else:
        got = incremental_merge(root, old_raw)
        if got is None:
            print("No files changed since the last run. Nothing to update (use --prune-only to just re-clean).")
            return
        extraction, inc, fresh = got
        detection = {"files": inc.get("new_files", {}), "all_files": inc.get("files", {}),
                     "total_files": inc.get("new_total", 0), "total_words": inc.get("total_words", 0),
                     "skipped_sensitive": inc.get("skipped_sensitive", []), "needs_graph": True}

    print(f"[prune] dropped {drop_guessed_cross_file(extraction)} guessed cross-file '{GUESS_RELATION}' links")
    G = recluster_and_write(extraction, old_raw, root, detection, a.force)

    from graphify.analyze import graph_diff
    from networkx.readwrite import json_graph
    diff = graph_diff(json_graph.node_link_graph(old_raw, edges="links"), G)
    print("[diff]", diff["summary"])

    if inc is not None:
        from graphify.detect import save_manifest
        from graphify.cli import _stamped_manifest_files
        files = _stamped_manifest_files(inc["files"], fresh, Path(root))
        save_manifest(files, root=root, scan_corpus={f for fl in inc["files"].values() for f in fl})
        cp = OUT / "cost.json"
        cost = (json.loads(cp.read_text(encoding="utf-8")) if cp.exists()
                else {"runs": [], "total_input_tokens": 0, "total_output_tokens": 0})
        cost["runs"].append({"date": datetime.now(timezone.utc).isoformat(), "input_tokens": 0, "output_tokens": 0,
                             "files": detection["total_files"]})
        cp.write_text(json.dumps(cost, indent=2), encoding="utf-8")
        print("[manifest] saved")

    if not a.no_html:
        subprocess.run([sys.executable, "-m", "graphify", "export", "html"], cwd=REPO, check=False)


if __name__ == "__main__":  # needed on Windows: extract() starts a process pool
    main()
