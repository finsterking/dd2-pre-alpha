# vgsim on the Super mod's pool (230 fights, greedy vs greedy, 230 CPU decks)

- fights: 230, crashed 1, not finished in 5000 steps 0
- cards in those decks with abilities: 1996; no 'not implemented' and no clash number: 1870 (93 %)
- hit 'not implemented': 110; use a number only our engine defines: 24 (whole pool: 588)

## Most frequent 'not implemented'

- condition 376: 3488
- cont action 833: 3208
- condition 369: 1929
- condition 382: 1624
- cont action 984: 1074
- condition 365: 901
- cont action 951: 635
- condition 1206: 575
- cont action 1400: 454
- condition 1812: 407
- cont action 1830: 393
- cont action 912: 386
- condition 1228: 239
- cont action 1536: 187
- condition 805: 182
- cont action 1266: 150
- condition 803: 141
- condition 808: 37
- condition 699: 31
- condition 393: 23
- condition 555: 22
- condition 457: 22
- action 848: 21
- condition 392: 20
- delayed row held by a card that moved since Demon Stealth Dragon, Shiranui "Oboro": 12
- action 1108: 12
- condition 733: 11
- condition 379: 8
- condition 1116: 8
- action 1253: 7

## Crashes (first 10)

### 1:167 fight 0
```
^^^^^^^^^^^^^^
  File "I:\Dear Days 2 Modded\Modding Stuff\tools\vgsim\players.py", line 197, in _attack
    target_pow = g.power(g.vg(op))
  File "I:\Dear Days 2 Modded\Modding Stuff\tools\vgsim\engine.py", line 895, in power
    c = self.card(uid)
  File "I:\Dear Days 2 Modded\Modding Stuff\tools\vgsim\engine.py", line 478, in card
    ins = self.inst[uid]
          ~~~~~~~~~^^^^^
KeyError: None
```
