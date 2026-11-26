"""UI sprite atlases: 2NBF texture containers (.tpc) and GTSF 4.70 sprite sheets (.gtx).

Card-text icons are drawn from `ui/common/cardtxticon/cardtxticon` (shared by every language) and
`[language/xx/]ui/common/cardtxticon/cardtxticon_language/cardtxticon_language` (word badges per
language). The text renderer (exe 0x1402bac58) draws icon code N (U+E06E + chr(N) in card text) as
sprite N + 31 (or N + 112 when [0x140c90290] == 1); the sheets hold the same 81 icons three times
(sprites 0-80, 81-161, 162-242), so codes run 0-49 and every one of them is the game's: codes 44-49
(GB1-3, GB, LB4, LB5) are drawn by text the game builds itself (Stride/Limit Break lines), so
redrawing them shows the badge there too (v13 showed D-Legion for GB1). Mod badges therefore get NEW
sprites appended after sprite 242, two per badge (the renderer's two sizes): code 50 + k uses sprites
243 + 2k (normal) and 244 + 2k (small). The engine DLL (vgdd2_engine.c, icon_sprite_cb) sends
codes >= 50 to those sprites; without it they draw sprite 81 + k. The 26 codes listed at exe
0x1407fcc90 come from the language sheet, all others from the shared one.
The game preloads both sheet files from COMP bundles (the .gtx and the .tpc sit in different ones),
so a redrawn sheet must be written into those bundles as well (modtool.icon_updates does it);
the standalone index entries alone change nothing in game (v7 showed GB1 for the D-Legion badge).

Unit state badges (the small icon the field shows on a hollowed or Malwyrm unit) come from the fight
sheet `ui/fight/fight` (standalone files, in no bundle; 665 sprites unmodded): Hollow is sprite 439
(0x1b7, a 48x78 ghost), Malwyrm 440 (0x1b8). Mod unit badges are appended as sprites 665, 666, ...
on one new page (add_unit_badges); the engine DLL (mpbadge.c) draws sprite 665 for [Mental Pollution].
World badges go on the same page after them (sprite 666 = Stray Garden, world_badge()): the field's
World badge pass 0x140350730 draws the Dark Night emblem (an animation of fight sheet sprites 401-410)
plus a label from the language sheet ui/fight/fight_language (sprites 0x37 / 0x38); engine worldbadge.c
draws sprite 666 of the fight sheet in the label's place for a player whose World is Stray Garden.

2NBF: '2NBF', u32 pages, u32 header size, u32 16, then per page name[0x80], u32 offset (from the
end of the header), u32 0, u32 size; pages are DDS files (32-bit RGBA or DX10 BC7), 16-aligned.
GTSF: 'GTSF', u32 0x18, '4.70', u32 offset of GFAN, u32 pages, u32 1; one GFUV block per page
('GFUV', u32 size, '3.00', u32 rects, name[0x24], rects of u16 x, y, w, h); GTSH ('GTSH', u32 size,
'4.70', u32 sprites, u32 parts, u32 extras, sprite records (u32 parts, u32 offset of the first part
from GTSH, i16 pivot x, i16 pivot y = about half the layout box), parts of 52 bytes (i32 page, -1 =
layout box only, u32 rect, i16 x, i16 y, u16 w, u16 h, ...), extras of 20 bytes); GFAN
(animations, kept as is). The game matches GFUV pages to 2NBF pages by name (hash of the page name,
0x1403dec70), so page order in the .tpc does not matter. Part +0x2c (u32) = colour offset, counted in
bytes FROM THE PART ITSELF to its 20-byte record among the extras (0 = none); the part setup 0x1403b8490
multiplies the four corner colours at record +4 into the quad. Adding sprites moves the parts and the
extras by different amounts, so append_sprite re-points every offset: before that fix (2026-10-29) every
coloured part of a modded sheet read its colours 52+ bytes off, which turned the fight screen's gradient
overlays orange (258 coloured parts in ui/fight/fight, 6 in the card-text sheet).
"""
import struct


def align16(n):
    return (n + 15) & ~15


class Nbf:
    def __init__(self, data):
        magic, n, hdr, sixteen = struct.unpack_from('<4sIII', data, 0)
        if magic != b'2NBF':
            raise ValueError('not a 2NBF container')
        self.sixteen = sixteen
        self.pages = []
        for i in range(n):
            e = 0x10 + 0x8C * i
            name = data[e:e + 0x80].split(b'\0')[0].decode()
            off, zero, size = struct.unpack_from('<III', data, e + 0x80)
            self.pages.append([name, data[hdr + off:hdr + off + size]])

    def build(self):
        hdr = align16(0x10 + 0x8C * len(self.pages))
        head = bytearray(hdr)
        struct.pack_into('<4sIII', head, 0, b'2NBF', len(self.pages), hdr, self.sixteen)
        body = bytearray()
        for i, (name, blob) in enumerate(self.pages):
            e = 0x10 + 0x8C * i
            head[e:e + 0x80] = name.encode().ljust(0x80, b'\0')
            struct.pack_into('<III', head, e + 0x80, len(body), 0, len(blob))
            body += blob + bytes(align16(len(blob)) - len(blob))
        return bytes(head + body)


def dds_rgba(image):
    """Uncompressed 32-bit DDS (R, G, B, A byte order, straight alpha, one mip) like the game's pages."""
    w, h = image.size
    head = bytearray(128)
    struct.pack_into('<4s7I', head, 0, b'DDS ', 124, 0x2100F, h, w, w * 4, 1, 1)
    struct.pack_into('<2I4s5I', head, 76, 32, 0x41, b'\0\0\0\0', 32, 0xFF, 0xFF00, 0xFF0000, 0xFF000000)
    struct.pack_into('<I', head, 108, 0x1000)
    return bytes(head) + image.convert('RGBA').tobytes()


class Gtsf:
    def __init__(self, data):
        magic, hsize, ver, gfan_off, npages, self.one = struct.unpack_from('<4sI4sIII', data, 0)
        if magic != b'GTSF' or ver != b'4.70':
            raise ValueError('not a GTSF 4.70 sprite sheet')
        pos = hsize
        self.pages = []                       # [name, [(x, y, w, h), ...], raw block]
        for _ in range(npages):
            tag, size, v, count = struct.unpack_from('<4sI4sI', data, pos)
            if tag != b'GFUV':
                raise ValueError(f'expected GFUV at {pos:#x}')
            name = data[pos + 0x10:pos + 0x34].split(b'\0')[0].decode()
            rects = [struct.unpack_from('<4h', data, pos + 0x34 + 8 * i) for i in range(count)]
            self.pages.append([name, rects, data[pos:pos + size]])
            pos += size
        tag, size = struct.unpack_from('<4sI', data, pos)
        if tag != b'GTSH':
            raise ValueError(f'expected GTSH at {pos:#x}')
        self.gtsh = bytearray(data[pos:pos + size])
        self.rest = data[pos + size:]                     # GFAN onwards
        if pos + size != gfan_off:
            raise ValueError('GFAN does not follow GTSH')
        self.nsprites = struct.unpack_from('<I', self.gtsh, 12)[0]

    def add_page(self, name, rects):
        block = bytearray(0x34 + 8 * len(rects))
        struct.pack_into('<4sI4sI', block, 0, b'GFUV', len(block), b'3.00', len(rects))
        block[0x10:0x34] = name.encode().ljust(0x24, b'\0')
        for i, r in enumerate(rects):
            struct.pack_into('<4h', block, 0x34 + 8 * i, *r)
        self.pages.append([name, list(rects), bytes(block)])
        return len(self.pages) - 1

    def record(self, index):
        """(parts, offset of the first part inside GTSH, pivot x, pivot y) of sprite `index`."""
        return struct.unpack_from('<IIhh', self.gtsh, 24 + 12 * index)

    def sprite_parts(self, index):
        """[(offset of the part inside GTSH)] for sprite `index`."""
        n, off, _, _ = self.record(index)
        return [off + 52 * k for k in range(n)]

    def part(self, at):
        return struct.unpack_from('<iIhhHH', self.gtsh, at)

    def set_part(self, at, page, rect, x, y, w, h):
        struct.pack_into('<iIhhHH', self.gtsh, at, page, rect, x, y, w, h)

    COLOUR = 0x2c        # u32 in a part: byte offset from the part to its colour record, 0 = none

    def colour_record(self, at):
        """Index of the colour record (among the extras) used by the part at GTSH offset `at`, or None."""
        off = struct.unpack_from('<I', self.gtsh, at + self.COLOUR)[0]
        if not off:
            return None
        ns, nparts, nextra = struct.unpack_from('<III', self.gtsh, 12)
        ext = 24 + 12 * ns + 52 * nparts
        rel = at + off - ext
        if rel < 0 or rel % 20 or rel // 20 >= nextra:
            raise ValueError(f'part at {at:#x}: colour offset {off:#x} does not point at a colour record')
        return rel // 20

    def check_colours(self):
        """Raise unless every part's colour offset points at a colour record. Returns the coloured count."""
        ns, nparts = struct.unpack_from('<II', self.gtsh, 12)
        first = 24 + 12 * ns
        return sum(self.colour_record(first + 52 * k) is not None for k in range(nparts))

    def append_sprite(self, parts, pivot, colours=None):
        """Add a sprite after the last one. parts: [52-byte part]; pivot: (x, y); colours: per new part the
        index of the colour record it uses, or None (default: none). Returns the sprite's index.
        The record table grows by 12 bytes, so every part offset moves by 12; the new parts go after
        the old ones (before the 20-byte extras), so the extras move by 12 + 52 per new part. Colour
        offsets count from the part itself, so every one is re-pointed at its record afterwards."""
        h = self.gtsh
        tag, size, ver, ns, nparts, nextra = struct.unpack_from('<4sI4sIII', h, 0)
        first = 24 + 12 * ns
        offs = [self.record(i)[1] for i in range(ns) if self.record(i)[0]]
        if offs and (min(offs) != first or size != first + 52 * nparts + 20 * nextra):
            raise ValueError('GTSH layout is not records, parts, extras')
        colours = list(colours) if colours is not None else [None] * len(parts)
        if len(colours) != len(parts) or any(c is not None and not 0 <= c < nextra for c in colours):
            raise ValueError(f'colours must give a record index (0-{nextra - 1}) or None for each new part')
        all_colours = [self.colour_record(first + 52 * k) for k in range(nparts)] + colours
        records = bytearray(h[24:first])
        for i in range(ns):
            struct.pack_into('<I', records, 12 * i + 4, struct.unpack_from('<I', records, 12 * i + 4)[0] + 12)
        old_parts = h[first:first + 52 * nparts]
        extras = h[first + 52 * nparts:]
        new_off = first + 12 + 52 * nparts
        records += struct.pack('<IIhh', len(parts), new_off, *pivot)
        body = records + old_parts + b''.join(bytes(p) for p in parts) + extras
        head = struct.pack('<4sI4sIII', tag, 24 + len(body), ver, ns + 1, nparts + len(parts), nextra)
        g = bytearray(head + body)
        new_first = first + 12
        new_ext = new_first + 52 * (nparts + len(parts))
        for k, c in enumerate(all_colours):
            at = new_first + 52 * k
            struct.pack_into('<I', g, at + self.COLOUR, 0 if c is None else new_ext + 20 * c - at)
        self.gtsh = g
        self.nsprites = ns + 1
        return ns

    def build(self):
        out = bytearray(0x18)
        body = b''.join(p[2] for p in self.pages)
        gfan = 0x18 + len(body) + len(self.gtsh)
        struct.pack_into('<4sI4sIII', out, 0, b'GTSF', 0x18, b'4.70', gfan, len(self.pages), self.one)
        return bytes(out) + body + bytes(self.gtsh) + self.rest


# The sizes of a wide word badge in the card-text sheets, as the game's own [Malwyrm] uses them:
# (first sprite of the set, layout box height, image height, image y). The renderer uses the first two.
BADGE_SETS = ((31, 30, 35, -3), (112, 24, 27, -2))
FIRST_BADGE_CODE = 50       # first code past the game's own (see the module docstring)
GAME_SPRITES = 243          # sprites in the unmodded shared sheet; badge sprites follow


def badge_sprite(code, size):
    """Sprite index of badge `code` (50, 51, ...) in size 0 (normal) or 1 (small)."""
    return GAME_SPRITES + len(BADGE_SETS) * (code - FIRST_BADGE_CODE) + size


def add_badges(gtx, tpc, badges, page_name='cardtxticon_mod_8888'):
    """Add wide badges as new icon codes. badges: [(code, RGBA image)] with codes 50, 51, ... in a row.
    Returns (gtx bytes, tpc bytes). One new page holds every badge in both sizes; each badge gets two
    new sprites (a layout box of its width and an image part on the new page), shaped like the game's
    own icon sprites; the game's sprites are left as they are."""
    from PIL import Image
    sheet, nbf = Gtsf(gtx), Nbf(tpc)
    if sheet.nsprites != GAME_SPRITES:
        raise ValueError(f'the card-text sheet has {sheet.nsprites} sprites, expected the unmodded {GAME_SPRITES}')
    badges = sorted(badges, key=lambda b: b[0])
    if [c for c, _ in badges] != list(range(FIRST_BADGE_CODE, FIRST_BADGE_CODE + len(badges))):
        raise ValueError(f'badge codes must be {FIRST_BADGE_CODE}, {FIRST_BADGE_CODE + 1}, ... in a row')
    renders, rects, y = [], [], 1
    for code, image in badges:
        for size, (first, box_h, img_h, img_y) in enumerate(BADGE_SETS):
            w = max(1, round(image.width * img_h / image.height))
            renders.append((code, size, first, box_h, img_h, img_y, image.resize((w, img_h), Image.LANCZOS)))
            rects.append((1, y, w, img_h))
            y += img_h + 2
    width = 1
    while width < max(r[2] for r in rects) + 2:
        width *= 2
    height = 1
    while height < y:
        height *= 2
    page = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    for r, (x, ry, w, h) in zip(renders, rects):
        page.alpha_composite(r[6], (x, ry))
    page_index = sheet.add_page(page_name, rects)
    nbf.pages.append([page_name + '.dds', dds_rgba(page)])
    for k, (code, size, first, box_h, img_h, img_y, im) in enumerate(renders):
        template = first + 44          # GB1's sprite of this size: a box part and an image part
        ats = sheet.sprite_parts(template)
        parts = [bytearray(sheet.gtsh[at:at + 52]) for at in ats]
        if len(parts) != 2:
            raise ValueError(f'sprite {template} has {len(parts)} parts (expected a box and an image)')
        box_w = im.width + 1
        struct.pack_into('<iIhhHH', parts[0], 0, -1, 0, 0, 0, box_w, box_h)
        struct.pack_into('<iIhhHH', parts[1], 0, page_index, k, 0, img_y, im.width, img_h)
        index = sheet.append_sprite(parts, (box_w // 2, sheet.record(template)[3]),
                                    [sheet.colour_record(at) for at in ats])
        if index != badge_sprite(code, size):
            raise ValueError(f'badge {code} size {size} landed on sprite {index}')
    if sheet.check_colours() != Gtsf(gtx).check_colours():
        raise ValueError('coloured part count changed')
    return sheet.build(), nbf.build()


FIGHT_SPRITES = 665         # sprites in the unmodded fight sheet ui/fight/fight.gtx; unit badges follow
HOLLOW_SPRITE = 439         # the game's Hollow unit badge: the template (one image part, pivot 0, 0)
UNIT_BADGE_HEIGHT = 78      # Hollow's and Malwyrm's badges are 78 px high


WORLD_BADGE = 'vgdd2_world_badge'   # image.info key: {'size': px, 'centre': [x, y]} marks a World badge


def world_badge(image, size, centre):
    """Mark `image` as a World badge for add_unit_badges: drawn by the field's World badge pass (engine
    worldbadge.c, in place of the Dark Night label, from 0x140350730) instead of on a unit. It is scaled so
    its longer side is `size` px and its centre lands on `centre` (x, y) of the label's own space: the
    game's labels (fight_language sprites 0x37 黒夜 63x40, 0x38 深淵黒夜 63x64) start at (0, 0) there and
    sit on the Dark Night emblem, whose rings are about 100 px across."""
    image = image.convert('RGBA')
    image.info[WORLD_BADGE] = {'size': int(size), 'centre': [int(v) for v in centre]}
    return image


def add_unit_badges(gtx, tpc, badges, page_name='FightBaseMod_8888'):
    """Append unit state badges to the fight sheet. badges: [(sprite, RGBA image)] with sprites 665, 666,
    ... in a row. Each image is cropped to what it draws and scaled to the Hollow badge's height; one new
    page holds them all. The page goes into the .tpc in name order (the game's pages are sorted).
    An image marked by world_badge() is a World badge instead: scaled to its own size, its one part placed
    so the image is centred on its `centre` (record pivot 0, 0, like the game's World labels)."""
    from PIL import Image
    sheet, nbf = Gtsf(gtx), Nbf(tpc)
    if sheet.nsprites != FIGHT_SPRITES:
        raise ValueError(f'the fight sheet has {sheet.nsprites} sprites, expected the unmodded {FIGHT_SPRITES}')
    badges = sorted(badges, key=lambda b: b[0])
    if [s for s, _ in badges] != list(range(FIGHT_SPRITES, FIGHT_SPRITES + len(badges))):
        raise ValueError(f'unit badge sprites must be {FIGHT_SPRITES}, {FIGHT_SPRITES + 1}, ... in a row')
    renders, rects, worlds, y = [], [], [], 1
    for sprite, image in badges:
        world = image.info.get(WORLD_BADGE)
        image = image.convert('RGBA')
        box = image.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
        if box:
            image = image.crop(box)
        if world:
            k = world['size'] / max(image.width, image.height)
            w, h = max(1, round(image.width * k)), max(1, round(image.height * k))
        else:
            w, h = max(1, round(image.width * UNIT_BADGE_HEIGHT / image.height)), UNIT_BADGE_HEIGHT
        renders.append(image.resize((w, h), Image.LANCZOS))
        rects.append((1, y, w, h))
        worlds.append(world)
        y += h + 2
    width = 1
    while width < max(r[2] for r in rects) + 2:
        width *= 2
    height = 1
    while height < y:
        height *= 2
    page = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    for im, (x, ry, w, h) in zip(renders, rects):
        page.alpha_composite(im, (x, ry))
    page_index = sheet.add_page(page_name, rects)
    dds_name = page_name + '.dds'
    at = next((i for i, p in enumerate(nbf.pages) if p[0].encode() > dds_name.encode()), len(nbf.pages))
    nbf.pages.insert(at, [dds_name, dds_rgba(page)])
    template = sheet.sprite_parts(HOLLOW_SPRITE)
    if len(template) != 1:
        raise ValueError(f'Hollow sprite {HOLLOW_SPRITE} has {len(template)} parts (expected one image)')
    for k, ((sprite, _), im, world) in enumerate(zip(badges, renders, worlds)):
        at = sheet.sprite_parts(HOLLOW_SPRITE)[0]
        part = bytearray(sheet.gtsh[at:at + 52])
        if world:   # centred on `centre`; Hollow's part otherwise (normal alpha blend, no colour record)
            x, y0 = world['centre'][0] - im.width // 2, world['centre'][1] - im.height // 2
            struct.pack_into('<iIhhHH', part, 0, page_index, k, x, y0, im.width, im.height)
            pivot = (0, 0)
        else:
            struct.pack_into('<iIhhHH', part, 0, page_index, k, 0, 0, im.width, im.height)
            pivot = sheet.record(HOLLOW_SPRITE)[2:]
        index = sheet.append_sprite([part], pivot, [sheet.colour_record(at)])
        if index != sprite:
            raise ValueError(f'unit badge {sprite} landed on sprite {index}')
    if sheet.check_colours() != Gtsf(gtx).check_colours():
        raise ValueError('coloured part count changed')
    return sheet.build(), nbf.build()


# Vintage nation flags for the engine's deck list tabs (deckfilter.c, engine v10.6.68). The Vintage tabs drew
# a flagship clan's emblem for each nation; the engine now looks for pages vflag01_mod_8888 .. vflag06_mod_8888
# in ui/common/icon/icon.tpc first (VINTAGE_NATIONS order = the tab order) and keeps the clan emblem when a
# page is missing. Pages only, no sprites: the game never draws them (it preloads icon.tpc from a COMP bundle,
# which keeps the unmodded copy); the engine reads the standalone file and fits each page into its 44 px icon.
VINTAGE_NATIONS = ('United Sanctuary', 'Dragon Empire', 'Star Gate', 'Dark Zone', 'Magallanica', 'Zoo')
FLAG_W, FLAG_H = 240, 160                   # the flag itself, 3:2 like the sources (350 x 234)
FLAG_FRAME = 6                              # light frame: about 1 px in the tab, so dark flags stand out
FLAG_FRAME_RGBA = (222, 226, 234, 255)


def vintage_flag_page(k):
    """Page name (without .dds) of vintage nation k (0 = United Sanctuary ... 5 = Zoo)."""
    return f'vflag{k + 1:02d}_mod_8888'


def vintage_flag(image):
    """The flag scaled to FLAG_W x FLAG_H inside its frame (the page image)."""
    from PIL import Image
    flag = image.convert('RGBA').resize((FLAG_W, FLAG_H), Image.LANCZOS)
    page = Image.new('RGBA', (FLAG_W + 2 * FLAG_FRAME, FLAG_H + 2 * FLAG_FRAME), FLAG_FRAME_RGBA)
    page.alpha_composite(flag, (FLAG_FRAME, FLAG_FRAME))
    return page


def add_vintage_flags(tpc, flags):
    """icon.tpc with one page per vintage nation flag. flags: [RGBA image] in VINTAGE_NATIONS order.
    Pages go in the game's page order (sorted by name, ignoring case)."""
    nbf = Nbf(tpc)
    if len(flags) != len(VINTAGE_NATIONS):
        raise ValueError(f'{len(flags)} vintage flags given, expected {len(VINTAGE_NATIONS)}')
    if any(p[0].lower().startswith('vflag') for p in nbf.pages):
        raise ValueError('icon.tpc already has vintage flag pages (expected the unmodded file)')
    for k, image in enumerate(flags):
        name = vintage_flag_page(k) + '.dds'
        at = next((i for i, p in enumerate(nbf.pages) if p[0].lower() > name.lower()), len(nbf.pages))
        nbf.pages.insert(at, [name, dds_rgba(vintage_flag(image))])
    return nbf.build()
