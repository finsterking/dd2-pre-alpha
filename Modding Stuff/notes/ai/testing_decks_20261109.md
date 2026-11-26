# BT16 / FC02 / EB10 testing decks (2026-11-09)

User: "build me the testing decks make them as good as possable this should be testing decks for fc02 eb10 and bt16".
31 lists `decks/top_{bt16,eb10,fc02}_*.txt` (comment header = game plan + which FC02 cards ride along, `name:` <= 21 chars,
`first:`), 50 cards, 16 triggers (4 heals), vintage pool only (BT01-BT16, EB01-EB10, TD01-TD16, FC02, PR). Period lists from
memory of the JP BT16 format (June-Aug 2014) and the EN FC02 / EB10 era; no web lookup this time. Written by the spec script
in the session scratchpad (gen_decks.py), checked with `vintage_decks.py --dry-run --only "top_*"` (0 problems) and ADDED to the
user's library (add only, game closed): 6 + 2 + 23 = 31 new decks, backups in Saved Games\VGDD2\DeckLibrary\history\
library_20261109_10243*.bin.

- BT16 (one per clan, the clan's FC02 bosses slotted in): Seeker Legion (Thing Saver / Alfred Exiv + Brutus / Locrinus),
  Deletor (Zaele / Gaele, Oksizz, Iggy, Progue, Igor), Brawler Legion (Big Bang Knuckle / Slash, Skybeat, Shotgun Blow / Lisei),
  Bluish Flame (Prominence Glare / Regulation Aglovale, Percival / Oath Aglovale, Monarch Sanctuary Alfred, Margaux), Blue Storm
  (Tetra-burst / Starless, Zaharias / Ianis, Demetrius), Spike Legion (Bloody Ogle / Frozen Ogle, Emerald / Silver Blaze, Dudley
  Lucifer).
- EB10: Duo Iori (+ Meer, Reit, Ciao FC02; B prints + 1 W Iori for the 4-copy name check), PRISM-Duo Lily (+ Vert EB06, Pacifica
  FC02/S07; Avon / Yarmouk fed by Vert's return).
- FC02 (one per boss archetype; the SP reprints where they belong): Jewel Knight (Camille), Majesty Lord (S01), Floral Magus,
  Tsukuyomi (S02), Revenger (Peredur), Phantom Blaster (S03 + PBD), Great Daikaiser (+ Shadowkaiser, Diard), Celestial Hellm,
  Persephone, Weathercloth (+ The End S04), Volcatops, Yozakuracongo (one critical in the clan: 4 stands), Kasumi Rogue,
  Eradicator (Twin Thunder + Vowing Sword S05), Blaukluger (Merkur), Perfect Raizer (S06), Halcion Reverse (Glendios build),
  Echo of Nemesis, Beast Tamer (Bunny Queen + Cracking Beast Tamer), Nightsnow, Machining (Warsickle), Trainee Minette, Musketeer
  (Elvira). Not covered: nothing (all 27 FC02 grade 3s + 2 mates + 7 SPs appear in some deck).

vgsim (scratchpad deck_check.py: each deck a mirror + three others, 40 fights each, curious players, state validated):
124 pairings, 4,960 fights, 0 crashes. Win rates are the greedy AI's, not the decks': Seeker Legion 77 %, Magus 70 %, Deletor 69 %
... Majesty Lord 28 %, Perfect Raizer 27 % (greedy cannot set up Blaster Blade + Dark in soul or count Raizers).
Known gaps: Spike Brothers / Narukami lean on cards the AI plays plainly; Nubatama has one critical trigger in the pool.
Not seen in game.
