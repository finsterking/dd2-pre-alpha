"""VGDD2.exe patch for the fan mod's online play.

1. Lobby tag. Online rooms are Steam lobbies tagged app_version = "ver.1.7.2",
   and room searches only list lobbies with the same tag (SetLobbyData at
   0x14003fd71, AddRequestLobbyListStringFilter at 0x14005ee01 / 0x140064c16).
   Changing those three strings to the mod's tag means modded players only meet
   each other, so nobody plays someone whose card data differs (that would
   desync). The window title string changes too, to show the mod is active.

2. Worldwide search. Neither lobby search (quick match 0x14005ee6b, room list
   0x140064cbd) sets a distance filter, so Steam uses its default: only lobbies
   in your own or nearby regions. The patch makes both searches call
   ISteamMatchmaking::AddRequestLobbyListDistanceFilter(Worldwide) (vtable +0x48)
   right before RequestLobbyList (vtable +0x20). The routine lives in two int3
   padding gaps between functions.

Only these bytes change; everything can be reverted exactly. Standard library only.
"""
import os
import re
import struct

ORIGINAL = b'ver.1.7.2'
LOBBY_STRINGS = (0x1406ac948, 0x1406b0af0, 0x1406b1498)  # lobby tag + the two lobby-search filters
TITLE_STRING = 0x14083bc78                                # "Cardfight!! Vanguard Dear Days 2(%s)"
SITES = LOBBY_STRINGS + (TITLE_STRING,)
EXE_TIMESTAMP = 0x6A052B59                                # Steam build ver.1.7.2

SEARCH_SITES = (0x14005ee6b, 0x140064cbd)
SEARCH_ORIGINAL = bytes.fromhex('488b08' '488b01' 'ff5020')  # mov rcx,[rax]; mov rax,[rcx]; call [rax+0x20]
PART1, PART1_ROOM = 0x1406929d2, 20                        # int3 gaps (verified unused, outside every function)
PART2, PART2_ROOM = 0x1405fc665, 17
WORLDWIDE = 3                                              # k_ELobbyDistanceFilterWorldwide


def part1_code():
    c = bytes.fromhex('488b08')          # mov rcx, [rax]        ISteamMatchmaking*
    c += bytes.fromhex('51')             # push rcx
    c += bytes.fromhex('4883ec20')       # sub rsp, 0x20         shadow space, stack stays 16-aligned
    c += bytes.fromhex('488b01')         # mov rax, [rcx]        vtable
    c += bytes([0x6a, WORLDWIDE, 0x5a])  # push 3 ; pop rdx      edx = Worldwide
    c += b'\xe9' + struct.pack('<i', PART2 - (PART1 + len(c) + 5))  # jmp part2
    return c


def part2_code():
    c = bytes.fromhex('ff5048')          # call [rax+0x48]       AddRequestLobbyListDistanceFilter(this, 3)
    c += bytes.fromhex('4883c420')       # add rsp, 0x20
    c += bytes.fromhex('59')             # pop rcx
    c += bytes.fromhex('488b01')         # mov rax, [rcx]
    c += bytes.fromhex('ff6020')         # jmp [rax+0x20]        RequestLobbyList(this), returns to the caller
    return c


def search_hook(site):
    return b'\xe8' + struct.pack('<i', PART1 - (site + 5)) + bytes.fromhex('0f1f4000')  # call part1 ; nop4


class Exe:
    def __init__(self, path):
        self.path = path
        self.data = bytearray(open(path, 'rb').read())
        pe = struct.unpack_from('<I', self.data, 0x3C)[0]
        self.timestamp = struct.unpack_from('<I', self.data, pe + 8)[0]
        nsec = struct.unpack_from('<H', self.data, pe + 6)[0]
        optsz = struct.unpack_from('<H', self.data, pe + 20)[0]
        self.base = struct.unpack_from('<Q', self.data, pe + 24 + 24)[0]
        self.sections = [struct.unpack_from('<8sIIII', self.data, pe + 24 + optsz + i * 40) for i in range(nsec)]

    def offset(self, va):
        rva = va - self.base
        for _, vsize, sva, rsize, raw in self.sections:
            if sva <= rva < sva + rsize:
                return raw + rva - sva
        raise ValueError(f'{va:#x} is not in the file')

    def read(self, va, n=len(ORIGINAL) + 1):
        o = self.offset(va)
        return bytes(self.data[o:o + n])

    def write(self, va, b):
        o = self.offset(va)
        self.data[o:o + len(b)] = b

    def tag_state(self, tag):
        values = {self.read(va) for va in SITES}
        if values == {ORIGINAL + b'\0'}:
            return 'original'
        if values == {tag + b'\0'}:
            return 'patched'
        if len(values) == 1 and re.fullmatch(rb'dd2fan\.\d\d\0', next(iter(values))):
            return 'older tag'  # an earlier fan package: safe to re-tag
        return 'other'

    def search_state(self):
        hooks = [self.read(s, 9) for s in SEARCH_SITES]
        p1, p2 = self.read(PART1, PART1_ROOM), self.read(PART2, PART2_ROOM)
        if all(h == SEARCH_ORIGINAL for h in hooks) and p1 == b'\xcc' * PART1_ROOM and p2 == b'\xcc' * PART2_ROOM:
            return 'original'
        c1, c2 = part1_code(), part2_code()
        if all(h == search_hook(s) for h, s in zip(hooks, SEARCH_SITES)) and p1.startswith(c1) and p2.startswith(c2):
            return 'patched'
        return 'other'

    def state(self, tag):
        """'original', 'patched' (tag + worldwide search), 'tag only' (v1 patch), or why it is not recognised."""
        if self.timestamp != EXE_TIMESTAMP:
            return 'unrecognised: not the VGDD2 ver.1.7.2 Steam build'
        t, s = self.tag_state(tag), self.search_state()
        if t == 'other' or s == 'other':
            return 'unrecognised: patched with a different tag or by something else'
        if t == 'older tag':
            return 'older tag'
        if t == s:
            return t
        return 'tag only' if t == 'patched' else 'unrecognised: search patched without the tag'

    def apply(self, tag):
        if len(tag) != len(ORIGINAL):
            raise ValueError(f'tag must be {len(ORIGINAL)} characters')
        for va in SITES:
            self.write(va, tag)
        c1, c2 = part1_code(), part2_code()
        assert len(c1) <= PART1_ROOM and len(c2) <= PART2_ROOM
        self.write(PART1, c1)
        self.write(PART2, c2)
        for s in SEARCH_SITES:
            self.write(s, search_hook(s))

    def revert(self):
        for va in SITES:
            self.write(va, ORIGINAL)
        self.write(PART1, b'\xcc' * PART1_ROOM)
        self.write(PART2, b'\xcc' * PART2_ROOM)
        for s in SEARCH_SITES:
            self.write(s, SEARCH_ORIGINAL)

    def save(self):
        tmp = self.path + '.tmp'
        with open(tmp, 'wb') as f:
            f.write(self.data)
        os.replace(tmp, self.path)
