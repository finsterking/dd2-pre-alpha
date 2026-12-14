# Commander hand-over 2026-12-05 night (c) - user asleep

Before this one: `handoff-commander-20261205b.md` (rules, PRs #22/#23). The user follows over Remote Control: short, plain replies.
Same rules: one owner per fix end to end; small fixes to I: once they pass; short steps; fewer sessions. Never launch the game, never touch E:,
F: read only. I: installs only with the game closed (tasklist; standing yes). Nothing outward (PRs, Discord, pushes, sending the testers' zip) and commit nothing without the user's yes.
AI work is ALLOWED again (user 2026-12-05 evening).

## Team (tell each your new id first)
- card-fixer-3 `local_b2205e7c-d3ea-4e25-83b2-40eaf25f9173` (handoff notes/handoffs/handoff-card-fixer-20261205b.md). Queue:
  1) finish the 1.8.45-T install on I: (retire fix: g_grants.py retail shapes; the base was rebuilt after a stray write at 15:51), then message
  the commander AND ai-lead "1.8.45-T on I:"; 2) vt109 Success off-by-one engine fix (vgsim-lead found it) -> I: + testers' zip engine;
  3) USER'S YES (quote): "go to super and add anything or fixes that we can use from the keywords to zeroth dragons gyza what ever u have
  my permisson to add it if its buged we will go back and fix it" -> port from the Super mod (F:\DD2 Super mod, read only) in small batches to I:,
  mirrored in vgsim; 4) Ideal Ego Messiah G-EB03/009. Dead-text cards: both are retail, none ours (closed).
- ai-lead `local_935a7674-bcec-45c5-b33a-b1ee5b65bc17` (notes ai_lead_20261205.md). Bad-move board (21 own AIs, ~80 s). guard_fit + boost_vanguard
  HELD: Leon 721 lost on the lists check (620->568, z -4.11), 725 flat; bisecting. 9170/9173/9691 (Ren/Misaki/Kai, his numbers, our newer logic,
  user's yes) are built in output/addon/vintage5_hotfix_20261205/new; vgsim test queued; install after 1.8.45-T (keeps his originals).
  Then: strict freeze check over all our AIs, more board patches, Leon G 722 pack-ready (do not ship). Author AIs 9102/9104/9108 hit the 60-action cap: report only.
- vgsim-lead `local_c5981195-eb92-43fc-83a6-931f3916dbc6`: paused until 1.8.45-T is on I:, then native cards (23 done, ~74 left) and the 4 recordings
  that don't replay to the end yet. Suite = only the 6 old failures. 163818 replays fully.
- adopt-1332 is GONE (session deleted).

## Morning job
Each worker leaves a morning summary in the shared notes folder
(C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_c4e9dc22-5345-4abc-80eb-32e0e82135cc).
Collect them into one short report for the user: what's on I:, what was ported from Super, what's held and why.

## Other
- graphify: `graphify-out/` = graph of Modding Stuff/tools (fresh 2026-12-05); team told to query before reading big files. Refresh with /graphify --update.
- Open from before: sleeves csleevesub.c guard push still pending (see 20261205b).
