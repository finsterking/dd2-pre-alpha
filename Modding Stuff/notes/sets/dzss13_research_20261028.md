# DZ-SS13 "Blaster Blade Start Deck" research (2026-10-28, user: "if i wanted to make a new starter deck ... is it possible")

Source: en.cf-vanguard.com cardlist expansion=253 (18 cards + 4 15thSP printings) and DingDongDB card pages
(sets/dzss13/_data/fetch_dingdongdb.py -> dingdongdb.json; JP twin set = DZ-SS14).

Same text as cards the game has (reuse them): 005 Energy Generator, 009 Cerrgaon (= D-PR/707), 013 Amartinoa
(= D-BT01/022, Over trigger), 018 Protection: Twincast (= DZ-BT03/043).
New (14, all Royal Paladin "Aichi icon" cards; DingDongDB links each to a classic BT01/BT02 card via "lk"):
001 King of Knights, Alfred (new text; the game's DZ-SS11/012 differs), 002 Blaster Blade (new text), 003 Wingal,
004 Barcgal (G0), 006 Soul Saver Dragon, 007 Gordon, 008 Gallatin, 010 Little Sage, Marron (new text), 011 Lien,
012 Iseult (sentinel), 014 Epona (crit), 015 Flogal (crit), 016 Margal (draw), 017 Elaine (heal).

Mechanics: "Aichi icon" does not exist in the game -> hidden marker row with an unused keyword + filter 8 (as the Bomb
markers). "Normal ride from a grade 3 with an Aichi icon and a different card name also becomes a persona ride"
(001, 006) needs an engine hook. Wingal's "until end of this fight" granted ACT, Marron's "ride without discarding next
turn", Gordon's "placed by the ability of Alfred" check, Gallatin's drop bind lock: look for real cards to copy.
Not built yet.
