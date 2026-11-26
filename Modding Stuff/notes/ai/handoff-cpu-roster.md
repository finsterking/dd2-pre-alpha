# active-memory handoff: VGDD2 CPU AI + 8-deck CPU roster

**Handoff #1** · 2026-11-19 · Lineage: #1 (2026-11-18/19): Ren Raging Form fix in Tristen's pack, cost-skipping test (no effect), retail AI dump, 8-deck CPU plan (md/xlsx), roster page with 180 real deck lists; next = DD2 cast gets the G cast's decks

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** CPU opponents for the user's Cardfight!! Vanguard Dear Days 2 (VGDD2) mod: every CPU fighter gets 4 deck slots per version (Easy / Normal / Hard / Very Hard) with real, strong deck lists, shown on a roster web page; later built into the game.
- **Done looks like:** every fighter (anime fighters AND the DD2 story cast) has 4 decks per version with full 50-card lists (+ G zone where G era), clean (single clan, era-legal, no Extreme Fight), visible on the roster page with card images and click-for-details.
- **Why:** the G-series cast is mostly not in the game (ZERO fighters parked), so their decks go to the DD2 cast.

## 2. About the user (as relevant to this work)
- Modder of VGDD2 (Steam, Windows); workbench `I:\Dear Days 2 Modded\Modding Stuff`; plays and tests in game themselves; non-native English, short messages, sometimes typos ("htmi" = html).
- Uses the Claude desktop app, sometimes over Remote Control (may not see the next-step box: always end with the question in the message too).

## 3. Style & communication
- **Language:** English.
- **Tone:** plain words, direct; explain results in game terms (decks, fighters, slots), not code terms.
- **Reply length:** short-to-medium; lead with what changed and the link.
- **Formatting:** headings + short bullets + tables for decks; markdown links to files; artifact links in bold.
- **Working style:** act without asking when the request is clear; show measured results; be honest about what was not checked. Ponytail mode: smallest complete change, no unasked scope.
- **Avoid:** narrow/unimaginative sourcing ("u are being limited by your imagination"); swapping a fighter's vanguard to an unrelated deck; low-quality images.

## 4. Hard rules (word for word where given)
1. NEVER launch the game; all testing in vgsim (tools/vgsim) or the browser preview.
2. Installs go to Tristen's pack first (`I:\Dear Days 2 Author`), H: and upstream PRs only when the user asks. "no PR until they say so".
3. Max 6 vgsim workers (RAM). Use `python -E -X utf8`, never `python3`. Scripts using vgsim `run_jobs` need `if __name__ == "__main__"` on Windows.
4. Tell the parallel sessions before installing into either game (C2 sets compatibility `local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1`, c2-g-sets `local_25924969-dd5e-4ebc-8f2a-ff3bcd51dad6`); send vgsim bugs to the C2 session.
5. Deck rule (user): "they dont need to be anime lists its just a gude line so you know what they play clan nation fav vanguard" → anime = guide for clan, nation, favourite vanguard only; the list = the STRONGEST real list for that vanguard from any source.
6. "no extreme fight ones" → never use Extreme Fight lists (ids with `-ef-` / "extreme" / names starting "EF "); they mix clans.
7. "every person needs 4 decks" → every fighter version gets 4 slots, no empty slot.
8. Reverse skins / outfits are the F7 version 2 of a fighter.
9. Real game folder E:\...\steamapps\common\VGDD2 is off limits (memory rule).

## 5. Corrections log
| # | Claude did | The user wanted |
|---|---|---|
| 1 | Example fighter with a Reverse skin (Kai) to explain F7 | "not for the game im explaning how it works!" and an example of someone without a Reverse skin, 8 decks (Ren) |
| 2 | Only decks the fighter played in the anime, slots left empty | "no i mean real Clans the decks can be lists from online, games, videos, wining decks as long as there best possable for them" |
| 3 | Plan limited to sets we have | "since this is a planing stage u can use stuff we dont have yet" |
| 4 | Excel sheet with a long list | "it looks bad can u make it a better layout" → grid layout |
| 5 | Only built decks had lists; no Reverse skins | "make all decks have lists ... every person needs 4 decks and alot of them heve reverse skins u dint add" |
| 6 | No G zones; images shrunk (84 px) | "it dont show g zones and the images are lq" → G zone section + full-size faces |
| 7 | Extreme Fight lists picked; Mamoru given Overlord | no Extreme Fight; Mamoru plays Blademaster; click a card for details |
| 8 | Swapped bosses to unrelated decks when no clean list | use every source (games, official lists, videos), keep the fighter's vanguard, repair lists |

## 6. Decisions
| Decision | Why |
|---|---|
| Ren 9170 in Tristen's pack patched with raging_order (tools/addon/fix_pack_ai.py) | user picked "Patch 9170 in pack"; vgsim bad retires 64 → 0, wins 87 → 94 |
| cost_cheap.lua NOT installed | 2,744 paired fights: 1426 → 1429 wins (no effect) |
| Slots: Easy = classic, Normal = Limit Break / Break Ride, Hard = Legion, Very Hard = G | user's order |
| Picker v6: candidates = every library + game list of the clan running the fav vanguard (3+ copies), strongest first; off-clan / too-new cards repaired with the most-played clean same-grade + same-trigger card; compose only if none | rules 5-7 |
| Mamoru and Kazumi are THEME fighters (4 lists holding Dragonic Blademaster / Shiranui, weak → strong) | user: Mamoru is Blademaster |
| Roster page images = full-size faces in per-set JSON files next to the page, loaded per fighter | 16 MB page limit |

## 7. Changed / rejected
- Anime-only decks → strongest real list of the fighter's clan + favourite vanguard (rule 5).
- Boss swap to another archetype when no clean list → keep the vanguard and repair the list.
- Embedded 84 px images → full-size 349×509 webp per set.
- Old artifact VJh2PEJR8GVVntssXrxcCw (deleted by the user) → new artifact K1oDiuEXnKerzARqkazZpS.
- ❌ cost_cheap.lua (no effect). ❌ Extreme Fight lists. ❌ Touken Ranbu cards in clan decks.

## 8. Data & facts (exact)
- Engine F7 versions: cpuversion.c `CV_MAX_MEMBERS 8` versions per fighter, 128 fighters, 512 extra AI files; CPU row slots = achievement.tbb columns 7 Very Hard, 8 Hard, 9 Normal, 10 Easy.
- Game card picker (exe 0x1401395d0): weighted DRAW; all weights 0 on a forced pick = random cards (vgsim now models it).
- Roster v6: 27 fighters, 45 versions, 180 decks, all 50 cards, 63 with a G zone, 0 need work, 8 repaired, 0 composed; 1752 card images in 95 files (121.2 MB); 9 "Re:" printings have no image.
- Reverse / outfit ids (version 2): Reverse Kai 61, Reverse Kamui 151, Link Joker Aichi 152, Chris 94, Leon 95, Misaki Season 3 outfit 96, Taishi 97, Naoki 98, Rekka 99, Asaka 110, Gouki 111, Kourin 112, Kenji Koutei outfit 113, Shingo 114, Takuto 115, Tetsu 116, Suiko 117.
- Built CPU decks already in game: 691 Kai THE BLOOD, 290 Reverse Kai Chaos Breaker, 170 Ren Revengers, 173 / 292 / 296 Misaki Tsukuyomi / Minerva / Yggdrasil, 720 / 721 Leon Maelstrom / Tetra-drive.
- Era buckets of the Super library: 1a Early BT01-03, 1b Limit Break BT04-08, 1c Break Ride BT09-11, 1d Legion BT12-17, "2 " G era.

## 9. People, terms & names
- **People:** Tristen = the user's friend (credit name for shared packs); the author = upstream VGDD2-Fan-Mod maintainer.
- **Terms:** "Tristen's pack" = author-way test install `I:\Dear Days 2 Author`; "DD2 cast" = the game's story fighters (Yuki, Rasen, Gosetsu, Kanji, Tatsuki, Masaru, Mika, Doshi, Kana, Yui, Haru, Kuro, Otowa, Kisato, Gaku, Roh, Taiji, Noi); "G cast" = G-series anime characters (Chrono, Shion, Tokoha, Taiyou, Kumi, Rummy …); F7 = version switch.
- **Names in use:** roster_spec.py, build_v6.py, assemble.py, template_v4.html, script_v4.js, faces.py, game_index.py.

## 10. Work state
| Item | Status | Version / location | Notes |
|---|---|---|---|
| Roster page | published | https://claude.ai/artifact/K1oDiuEXnKerzARqkazZpS ; file `Modding Stuff/output/cpu_plan/cpu_roster_v2.html` + `img/*.json` | publish = page + img files in 3 batches under 64 MB with `root: "Modding Stuff/output/cpu_plan"` |
| Roster builders | current | `Modding Stuff/output/cpu_plan/src` (roster_spec.py = deck choices; build_v6.py → data_v3.json + img/; assemble.py → page) | run from tools: `python -E -X utf8 <src>/build_v6.py` (~15 min, background), then `python -E -X utf8 assemble.py` in src |
| Plan text + xlsx | older (pre-v6) | `Modding Stuff/notes/ai/cpu_eight_deck_plan_20261119.md/.xlsx` | not updated to v6 picks |
| Ren fix in Tristen's pack | installed | AI 9170 wrapped | undone by an author package reinstall; lasting fix needs a PR (user's OK) |
| Retail AI dump | done | `Modding Stuff/output/retail_ai` | 254 files + listings |
| DD2 cast decks | done 2026-11-19 | roster v6: 45 fighters, 63 versions, 252 decks (all 50 cards, 0 need work), artifact version 13 | fighters 1-18: Easy = own game recipe 130-146, Normal = strongest list of that vanguard, Hard/Very Hard = same-clan G character early/last form (references/g_cast_decks_wiki_20261119.md, tool src/g_cast_wiki.py); Chrono + Mamoru now in evolution order; picker: G-unit bosses match the G zone, Touken '-pair-' mixes excluded, wiki anime list filled to 50 as last resort before compose |
| 4 deck tweaks (Ren + Dragruler, Kai + Thunder Break, Leon + Glory Maelstrom, Leon Diamantes for Benedict) | approved, not done | — | in-game CPU decks |
| CPU Stride (B3) | not started | — | needed before any G deck in game |

Deck sources: `F:\DD2 Super Mod Data\features\decks\readable\INDEX.csv` (5,743 vintage lists, tier 0 = top) and `Modding Stuff/decks/from_games` (615 game lists, 65 tagged by fighter). Card faces: game textures via faces.py, else `F:\DD2 Super Mod Data\sets\*\*\faces`.

## 11. Next steps
1. **Next action:** research the G cast (wiki character pages): each character's clan, nation and favourite vanguard per season; save to `Modding Stuff/references/` (no guessing).
2. Match each G-cast deck to the DD2 cast member of the same clan (DD2 archetypes: `notes/ai/cpu_deck_ideas_20261118.md` "Story fighters" table); give every DD2 fighter 4 slots (+ version 2 where they have one) in roster_spec.py.
3. Rebuild with build_v6.py, assemble, check in the browser preview (`.claude/launch.json` "cpu-plan", port 8769), republish to the same artifact.
4. Later: the 4 approved deck tweaks, CPU Stride, Chrono's main-phase loop.

## 12. Open questions ⚠️
- Which DD2 fighter gets which G-cast deck when two share a clan (e.g. Royal Paladin: Yuki, Kisato)? → ask the user after the research.
- Do DD2 fighters get a version 2 (F7)? Unknown; default = only where a skin exists.

## 13. Re-attach checklist
- Nothing to attach (all files are on disk at the paths above).

---
<sub>Audit: 13/13 sections · 9 rules · 8 corrections · 25 data points · secrets removed: none found · generated by active-memory</sub>

- 2026-11-19: every G-era deck (100) now has a full 16-card G zone: build_v6.py fill_g() tops up with the clan's most-played G units from real lists (max 4 per name), note on the deck says how many were added. Artifact v15.
