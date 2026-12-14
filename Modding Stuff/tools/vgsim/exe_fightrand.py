"""VGDD2 fight RNG + deck shuffle + .vgr reader, reimplemented from VGDD2.exe (read-only RE, vgsim-lead 2026-12-01; facts and
proofs: side-session-notes .../vgsim_replay_rng_gv_20261201.md). Used by oracle_replay.py.

FightRand (fighter+0xa10): +0 vtable, +8 seed, +0xc stream A x[4], +0x1c stream B x[4].
  seed   0x140153af0  MT-style init, 8 words in a row (A0..A3, B0..B3), word i = f(prev) + (i % 4)
  draw A 0x1401539f0  (rand, n) -> xorshift128(A) % n   (n <= 0 -> 0, no draw)
  draw B 0x140153950  same on B
  draw   0x140153a90  (rand, stream 0/1, n) same, stream picked by index
  range  0x140153a40 (A) / 0x1401539a0 (B): (rand, lo, hi) -> lo + next % (hi - lo)  (hi - lo <= 0 -> lo, no draw)
Shuffle 0x140138180 (fighter, stream, src vec, dst vec), wrappers 0x1401370d0 (fighter, stream, zone) /
0x140136ff0 (fighter, stream, vec, out). Index 0 = top of deck (deck_top 0x140134690 reads data[0]).
"""
import struct

M = 0xFFFFFFFF


class FightRand:
    def __init__(self, seed=None, state=None):
        if state is not None:                      # 8 words: A[4] + B[4]
            self.s = [list(state[0:4]), list(state[4:8])]
            return
        w, out = seed & M, []
        for i in range(8):
            w = ((w ^ (w >> 30)) * 0x6C078965 + (i % 4)) & M
            out.append(w)
        self.s = [out[0:4], out[4:8]]
        self.draws = [0, 0]

    def next(self, k):                              # raw xorshift128 (Marsaglia), returns new w
        x, y, z, w = self.s[k]
        t = (x ^ (x << 11)) & M
        nw = (w ^ (w >> 19) ^ t ^ (t >> 8)) & M
        self.s[k] = [y, z, w, nw]
        if hasattr(self, "draws"):
            self.draws[k] += 1
        return nw

    def rand(self, k, n):                           # 0x140153a90 / a: k=0, b: k=1
        return 0 if n <= 0 else self.next(k) % n

    def range(self, k, lo, hi):                     # 0x140153a40 (k=0) / 0x1401539a0 (k=1)
        return lo if hi - lo <= 0 else lo + self.next(k) % (hi - lo)

    def words(self):
        return self.s[0] + self.s[1]


def _overhand(rng, k, cards, hi=4, lo=1):
    """0x140137ee0 (fighter, stream, src, hi=4, lo=1, dst): chunks off the top, each chunk put on top of the new pile."""
    n = len(cards)
    span = max(hi - lo, 1)                          # 3
    base = hi - span + lo                           # 2 -> rand(2)
    add = 1 if n < base + span else span            # chunk = 3 + rand(2), or 1 + rand(2) for decks under 5
    src, dst = list(cards), []
    for _ in range(n):
        if not src:
            break
        c = min(rng.rand(k, base) + add, len(src))
        dst = src[:c] + dst
        del src[:c]
    return dst


def shuffle(rng, k, cards):
    """0x140138180: 7-pile deal, piles picked up in random order, then 5 overhand passes. Index 0 = top."""
    n = len(cards)
    if n <= 1:                                      # 0x140136ff0 / 0x1401370d0: no shuffle, no draw
        return list(cards)
    w = list(cards)
    piles = [[] for _ in range(7)]
    for i in range(n):                              # even i: bottom card, odd i: top card -> pile i % 7
        piles[i % 7].append(w.pop(0) if i & 1 else w.pop())
    order, w = list(range(7)), []
    for _ in range(7):                              # rand(7), rand(6) ... rand(1) (rand(1) still draws)
        j = rng.rand(k, len(order))
        w += piles[order.pop(j)]
    for _ in range(5):
        w = _overhand(rng, k, w)
    return w


# ---- .vgr reading (format: replay.c RpHeader / RpDecision) ----
HDR = 1864


def read_vgr(path):
    d = open(path, "rb").read()
    hsize = struct.unpack_from("<I", d, 8)[0]
    kind, reg, sdmg, tl = struct.unpack_from("<iiii", d, 44)
    rng = [list(struct.unpack_from("<9I", d, 72 + 36 * k)) for k in range(2)]
    flats = [d[216 + 0x338 * k: 216 + 0x338 * (k + 1)] for k in range(2)]
    evs, off = [], hsize
    while off + 4 <= len(d):
        t, size = struct.unpack_from("<HH", d, off)
        off += 4
        body = d[off:off + size]
        off += size
        if t == 2:
            slot, side, req = struct.unpack_from("<HHi", body, 0)
            r = list(struct.unpack_from("<8I", body, 8))
            check, gl = struct.unpack_from("<IH", body, 40)
            evs.append(dict(t=2, slot=slot, side=side, req=req, rng=r, check=check, gv=body[46:46 + gl]))
        elif t == 1:
            evs.append(dict(t=1, rng=[list(struct.unpack_from("<8I", body, 32 * k)) for k in range(2)]))
        else:
            evs.append(dict(t=t, body=body))
    # RpHeader.options[0x3F] = 0x4E: recorded under the NEW Vintage rules (vintrules.c VR_REPLAY_MARK)
    return dict(kind=kind, reg=reg, rng=rng, flats=flats, events=evs, vintage_new=d[215] == 0x4E,
                dskill=list(struct.unpack_from("<2i", d, 64)))   # RpHeader.dskill: the D Skill in effect per slot


def flat_gdeck(flat):
    """flat +0x10 record +0x15c: 16 u32 G deck ids (0 = empty); their record indexes follow the deck's (50 + k, INFERRED from
    the GV of 20261201-102152: player 1's record 61 = its G unit)"""
    return [c for c in struct.unpack_from("<16I", flat, 0x10 + 0x15C) if c]


def flat_ride(flat):
    """Standard (reg 1) ride deck: deck record +0xf0, 6 u32 card ids (0 = empty; sub_1402cec70, read by fighter_zone_setup)"""
    return list(struct.unpack_from("<6I", flat, 0x10 + 0xF0))


def flat_deck(flat):
    """flat +0xc seed, +0x10 deck record: 50 u32 card ids (0 = empty), record +0x1d4 regulation, +0x1ac vintage first vanguard."""
    rec = 0x10
    ids = list(struct.unpack_from("<50I", flat, rec))
    reg = struct.unpack_from("<I", flat, rec + 0x1D4)[0]
    fv = struct.unpack_from("<I", flat, rec + 0x1AC)[0]
    seed = struct.unpack_from("<I", flat, 0xC)[0]
    return seed, ids, reg, fv


def start_deck(flat):
    """Deck after fighter_zone_setup 0x140136da0, before its shuffle: list of card RECORD indexes, index 0 = top.
    Record index = creation order (fighter+0x460, 0xe8 each): the deck cards come first, one per non-zero
    slot 0..49 (zone_setup_deck_cards 0x1401373c0); GV card entries name cards by this index (byte 2).
    Returns (seed, deck, rec_to_id, reg)."""
    seed, ids, reg, fv = flat_deck(flat)
    rec_to_id = [c for c in ids if c]
    deck = list(range(len(rec_to_id)))
    if reg == 2 and fv in rec_to_id:                # 0x1401387d0: first deck card with id == record+0x1ac -> VC
        deck.remove(rec_to_id.index(fv))            # order-preserving erase (0x1401313e0)
    # reg 1 (INFERRED, not tested): the ride deck (6 slots, 0x1402cec70) is created after the deck, its grade 0 goes to VC
    return seed, deck, rec_to_id, reg


def opening(flat):
    """fighter_init 0x140136640: seed from flat+0xc, zone setup, deck shuffle on stream A. -> (rng, deck)"""
    seed, deck, rec_to_id, reg = start_deck(flat)
    rng = FightRand(seed)
    return rng, shuffle(rng, 0, deck)


def mulligan(rng, deck, hand, returned):
    """FightActPhaseFirstHand 0x1400df000 states 7-11: return the chosen cards to the BOTTOM in the command's order
    (FightActReturnDeck, flags 0 -> AppendCard 0x15 = append at the end, no random order), draw back to 5 from the
    top, then FightActShuffle (deck shuffle, stream A). Nothing returned -> no draw, no shuffle."""
    if not returned:
        return deck, hand
    hand = [c for c in hand if c not in returned]
    deck = deck + list(returned)
    n = len(returned)
    hand, deck = hand + deck[:n], deck[n:]
    return shuffle(rng, 0, deck), hand



# ---- GV command (0x20c; writer 0x140149b80, rebuild 0x140149ff0) ----
# +0 'GV', +2 u16 flags (cmd+0x14), +4 answer kind (cmd+0x10; 0x1e = pass/end/none), +5..+8 counts n1 cards,
# n2 circles, n3 ints, n4 cards (2nd group set), +9 deciding side (cmd+8, not read back), +0xa request kind (cmd+0xc),
# entries from +0xc in that order, 4 bytes each:
#   card   [group, side (card+0x14), record index (card+0x1c, low byte), 0]; NULL = [group, ff, ff, 0]
#   circle [side (fighter+0x108 = flat+0), circle, 0, 0]
#   int    raw u32
REQ = {  # think request kind -> meaning (R = read in exe, P = proven on recordings, I = inferred from recordings)
    1: "janken hand (int) I", 2: "go first/second (int) R", 3: "mulligan: returned cards P",
    5: "ride from hand (card / none) I", 6: "ride deck cost: the hand card (+ int) I", 7: "main: call card+circle (ans 7) / ACT card+int (ans 0x10) / end 0x1e I",
    8: "attack: group0 [attacker, booster|NULL], group1 [target] R", 9: "guard: group0 guarded, group1 guardians; 0x1e none I",
    10: "critical trigger [crit, power] I", 12: "draw trigger [power] I", 13: "heal trigger [damage card|NULL, power] I",
    14: "stand trigger [stand|NULL, power] R", 15: "effect card(+circle) select (request 0xf) R/I",
    16: "which waiting AUTO (int; 0x1e none) R", 17: "cost / may answer (cards; 0x1e decline) I",
    18: "empty ack, both players I", 19: "repeated card picks (?)", 22: "ability source pick (card|NULL) I",
    27: "numbered choice (int) I", 28: "card pick I", 29: "2-card pick I", 30: "rigged trigger check R", 41: "Stride R",
}


def gv_decode(g):
    n1, n2, n3, n4 = g[5:9]
    e = [g[12 + 4 * i: 16 + 4 * i] for i in range(n1 + n2 + n3 + n4)]
    card = lambda b: None if b[1] == 0xFF else (b[0], b[1], b[2])          # (group, side, record)
    return dict(req=g[10], answer=g[4], side=g[9], flags=g[2] | g[3] << 8,
                cards=[card(b) for b in e[:n1]],
                circles=[(b[0], b[1]) for b in e[n1:n1 + n2]],
                ints=[int.from_bytes(b, "little") for b in e[n1 + n2:n1 + n2 + n3]],
                cards2=[card(b) for b in e[n1 + n2 + n3:]])


if __name__ == "__main__":                          # self-check: known xorshift128 vector + shuffle is a permutation
    r = FightRand(state=[123456789, 362436069, 521288629, 88675123, 0, 0, 0, 0])
    assert r.next(0) == 3701687786                  # Marsaglia's xor128 first output for its default seeds
    r = FightRand(1)
    deck = list(range(50))
    out = shuffle(r, 0, deck)
    assert sorted(out) == deck and out != deck
    d = gv_decode(bytes.fromhex("4756 0000 0903 0000 0001 0800 0001 1e00 00ff ff00 0100 1600"))
    assert d["req"] == 8 and d["cards"] == [(0, 1, 0x1E), None, (1, 0, 0x16)]
    print("ok", r.draws)
