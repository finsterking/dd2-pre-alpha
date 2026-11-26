# vgsim on the Super mod's pool (11560 fights, greedy vs greedy, 11560 CPU decks)

- fights: 11560, crashed 34, not finished in 5000 steps 0
- cards in those decks with abilities: 13353; no 'not implemented' and no clash number: 11069 (82 %)
- hit 'not implemented': 2146; use a number only our engine defines: 233 (whole pool: 588)

## Most frequent 'not implemented'

- condition 369: 755445
- condition 699: 184534
- cont action 833: 178185
- cont action 1202: 82080
- cont action 912: 80919
- condition 376: 79349
- cont action 1265: 67661
- cont action 1233: 62157
- condition 1654: 49560
- cont action 1799: 47822
- condition 393: 45072
- cont action 1850: 39990
- cont action 1164: 38915
- condition 382: 34427
- cont action 1266: 34312
- cont action 1053: 32644
- cont action 163: 31799
- condition 750: 31656
- cont action 1613: 29588
- cont action 1276: 28436
- condition 436: 27348
- condition 804: 25485
- condition 1128: 24149
- condition 365: 22255
- condition 1709: 21865
- condition 1712: 21830
- condition 496: 20997
- cont action 817: 20896
- cont action 818: 20848
- cont action 1610: 20807

## Crashes (first 10)

### tsv:jp-rcp-3254 fight 0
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
### tsv:jp-rcp-3469 fight 0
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
### tsv:cl-corocoro-3 fight 0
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
### tsv:yt-23424 fight 0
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
### tsv:jp-rcp-3854 fight 0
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
### tsv:jp-rcp-3482 fight 0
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
### tsv:jp-rcp-3507 fight 0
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
### tsv:jp-rcp-3997 fight 0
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
### tsv:dl-55KNF fight 0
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
### tsv:prem-cov-P12-G-EB02-007-a0 fight 0
```
 Modded\Modding Stuff\tools\vgsim\players.py", line 83, in choose
    m = f(g, i, moves, ctx) if f else None
        ~^^^^^^^^^^^^^^^^^^
  File "I:\Dear Days 2 Modded\Modding Stuff\tools\vgsim\players.py", line 113, in _ride
    vg = g.card(g.vg(i))
  File "I:\Dear Days 2 Modded\Modding Stuff\tools\vgsim\engine.py", line 478, in card
    ins = self.inst[uid]
          ~~~~~~~~~^^^^^
KeyError: None
```
