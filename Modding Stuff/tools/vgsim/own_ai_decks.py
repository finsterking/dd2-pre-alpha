"""The installed CPU recipes that run OUR AI (fight_ai_6NNN): `python -m vgsim.own_ai_decks` prints a train --decks list.
The author install numbers vintage recipes his own way, so own_ai.DECKS keys are not his recipe ids."""
from . import carddb as cdb


def own_decks(db=None):
    db = db or cdb.load_db()
    out = []
    for reg, tag in ((cdb.STANDARD, "s"), (cdb.VINTAGE, "")):
        for r in sorted(db["recipes"][reg]):
            try:
                d = cdb.load_deck(r, reg, db)
            except Exception:
                continue
            if d.ai_file and 6000 <= int(d.ai_file) < 7000:
                out.append((f"{tag}{r}", int(d.ai_file), d.name, bool(d.problems)))
    return out


if __name__ == "__main__":
    rows = own_decks()
    for spec, ai, name, bad in rows:
        print(f"{spec:6} ai {ai}  {name}{'  (deck problems)' if bad else ''}")
    print(",".join(s for s, _, _, bad in rows if not bad))
