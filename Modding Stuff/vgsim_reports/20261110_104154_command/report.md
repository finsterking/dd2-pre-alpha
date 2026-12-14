# vgsim shapes: Row shape lint

- command: `vgsim shapes --set BT16 TD16`
- done, 1 s


```
shapes: 181 cards checked against 3847 shapes of every other card: 19 unseen, 0 allowed, 4 on our engine numbers
  UNSEEN select: zone 0x1a0000 filt (2,) gradecmp 0 nummode 0x1 place 1 chooser 256 per 0  (10x: TD16/001 #1 step 1, TD16/006 #0 step 1, BT16/003 #2 step 1, ...)
  UNSEEN condition: kind 7 zone 0x10006 filt (2,) gradecmp 0 subject 0 countcmp 1  (7x: TD16/009 #0 step 0, TD16/013 #1 step 0, BT16/012 #1 step 0, ...)
  UNSEEN effect: action 197 target 0x2000e tfilt () dur 4 while 0 cond 0 replace 0  (5x: BT16/008 #1 step 0, BT16/009 #0 step 0, BT16/113 #2 step 0, ...)
  UNSEEN effect: action 203 target 0x2000e tfilt () dur 4 while 0 cond 0 replace 0  (5x: BT16/008 #1 step 0, BT16/009 #0 step 0, BT16/113 #2 step 0, ...)
  UNSEEN effect: action 300 target 0x2000e tfilt () dur 4 while 0 cond 0 replace 0  (5x: BT16/008 #1 step 0, BT16/009 #0 step 0, BT16/113 #2 step 0, ...)
  UNSEEN condition: kind 7 zone 0x3000f filt () gradecmp 0 subject 0 countcmp 2  (4x: BT16/043 #0 step 0, BT16/090 #0 step 0, BT16/096 #0 step 0, ...)
  UNSEEN condition: kind 7 zone 0x10007 filt (2,) gradecmp 0 subject 0 countcmp 1  (2x: BT16/060 #0 step 0, BT16/066 #1 step 0)
  UNSEEN effect: action 41 target 0x2b0000 tfilt () dur 0 while 0 cond 0 replace 0  (2x: BT16/053 #1 step 0, BT16/138 #2 step 0)
  UNSEEN select: zone 0x1a0000 filt () gradecmp 0 nummode 0x1 place 1 chooser 256 per 0  (2x: BT16/035 #0 step 1, BT16/077 #0 step 1)
  UNSEEN select: zone 0x50009 filt () gradecmp 0 nummode 0x1 place 1 chooser 256 per 0  (2x: BT16/024 #2 step 0, BT16/052 #0 step 0)
  UNSEEN select: zone 0x50009 filt () gradecmp 0 nummode 0x2 place 1 chooser 256 per 0  (2x: BT16/023 #1 step 0, BT16/S12 #1 step 0)
  UNSEEN condition: kind 7 zone 0x10006 filt () gradecmp 0 subject 0 countcmp 1  (1x: BT16/033 #1 step 0)
  UNSEEN condition: kind 7 zone 0x1000a filt (1,) gradecmp 0 subject 0 countcmp 1  (1x: BT16/031 #0 step 0)
  UNSEEN cost: type 7 zone 0x30009 filt (65552, 2) place 0 gradecmp 5 condkind 0  (1x: BT16/113 #2 step 0)
  UNSEEN effect: action 107 target 0x210000 tfilt () dur 1 while 0 cond 0 replace 2  (1x: BT16/063 #0 step 0)
  UNSEEN effect: action 55 target 0x210000 tfilt () dur 2 while 0 cond 0 replace 2  (1x: BT16/013 #0 step 0)
  UNSEEN select: zone 0x10006 filt () gradecmp 0 nummode 0x2 place 0 chooser 256 per 0  (1x: BT16/036 #0 step 0)
  UNSEEN select: zone 0x1a0000 filt (3,) gradecmp 0 nummode 0x1 place 1 chooser 256 per 0  (1x: BT16/085 #0 step 1)
  UNSEEN select: zone 0x50009 filt () gradecmp 2 nummode 0x1 place 0 chooser 256 per 0  (1x: BT16/070 #0 step 0)
exe check: 0 grade filters on zone lows whose exe branch never reads the grade
```
