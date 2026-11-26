"""PC card textures (2NBF + uncompressed RGBA DDS) <-> Switch (2NBF + XTX, Tegra block-linear RGBA8).
Only what card faces need: one page, one mip, RGBA8. A retail Switch file of the same size is the template,
so every header field stays as the game expects and only the pixels change."""
import struct, zlib

GOB_W, GOB_H = 64, 8  # bytes x rows


def _gob_offset(x, y):
    # byte (x, y) inside one 64x8 GOB
    return ((x % 64) // 32) * 256 + ((y % 8) // 2) * 64 + ((x % 32) // 16) * 32 + (y % 2) * 16 + (x % 16)


def _block_height(height):
    bh = 16
    while bh > 1 and height <= (bh // 2) * GOB_H:
        bh //= 2
    return bh


def swizzle(linear, width, height, bpp=4, deswizzle=False):
    pitch = width * bpp
    gobs_x = (pitch + GOB_W - 1) // GOB_W
    bh = _block_height(height)
    out = bytearray(len(linear))
    for y in range(height):
        block_row, gob_in_block = divmod(y // GOB_H, bh)
        row_base = block_row * gobs_x * bh * 512 + gob_in_block * 512
        for x in range(0, pitch, 16):  # 16-byte runs are contiguous in a GOB
            off = row_base + (x // GOB_W) * bh * 512 + _gob_offset(x, y)
            lin = y * pitch + x
            if deswizzle:
                out[lin:lin + 16] = linear[off:off + 16]
            else:
                out[off:off + 16] = linear[lin:lin + 16]
    return bytes(out)


def unlcd1(d):
    return zlib.decompress(d[8:]) if d[:4] == b'LCD1' else d


def lcd1(d):
    return b'LCD1' + struct.pack('<I', len(d)) + zlib.compress(d, 9)


def dds_pixels(pc_tpc):
    """(width, height, RGBA bytes) of a PC .tpc (2NBF, one DDS page)."""
    d = unlcd1(pc_tpc)
    hdr = struct.unpack_from('<I', d, 8)[0]
    dds = d[hdr:]
    assert dds[:4] == b'DDS ', 'not a DDS page'
    h, w = struct.unpack_from('<II', dds, 12)
    return w, h, dds[128:128 + w * h * 4]


def _xtx_image(sw):
    """offset and size of the image block inside a decompressed Switch .tpc, plus width/height."""
    hdr = struct.unpack_from('<I', sw, 8)[0]
    x = hdr
    assert sw[x:x + 4] == b'DFvN'
    p = x + struct.unpack_from('<I', sw, x + 4)[0]
    w = h = None
    while sw[p:p + 4] == b'HBvN':
        bsize, dsize, doff = struct.unpack_from('<IQQ', sw, p + 4)
        btype = struct.unpack_from('<I', sw, p + 0x18)[0]
        data = p + doff
        if btype == 2:
            w, h = struct.unpack_from('<II', sw, data + 0x0C)
        elif btype == 3:
            return data, dsize, w, h
        p = data + dsize
    raise ValueError('no XTX image block')


def _flip(px, w, h):
    # Switch stores rows bottom first (checked against retail faces on both platforms)
    return b''.join(px[(h - 1 - y) * w * 4:(h - y) * w * 4] for y in range(h))


def switch_pixels(sw_tpc):
    """(width, height, RGBA top row first) of a Switch .tpc."""
    sw = unlcd1(sw_tpc)
    off, size, w, h = _xtx_image(sw)
    return w, h, _flip(swizzle(sw[off:off + w * h * 4], w, h, deswizzle=True), w, h)


def pc_pages(pc_tpc):
    """[(name, width, height, RGBA)] of every page of a PC .tpc (2NBF: u32 count, u32 header size, then per page
    name[0x80] + u64 offset + u32 size; offsets count from the header end)."""
    d = unlcd1(pc_tpc)
    n, hsize = struct.unpack_from('<II', d, 4)
    out = []
    for k in range(n):
        e = 0x10 + 0x8C * k
        name = d[e:e + 0x80].split(b'\0')[0].decode('ascii')
        off, size = struct.unpack_from('<QI', d, e + 0x80)
        dds = d[hsize + off:hsize + off + size]
        bits = struct.unpack_from('<I', dds, 88)[0]
        h, w = struct.unpack_from('<II', dds, 12)
        if dds[84:88] == b'DX10':     # BC7 pages (fightmenu sheet): decoded to RGBA8 by Pillow
            import io
            from PIL import Image
            out.append((name, w, h, Image.open(io.BytesIO(dds)).convert('RGBA').tobytes()))
            continue
        assert dds[:4] == b'DDS ' and bits in (16, 32), f'{name}: not a 16 / 32-bit DDS page'
        px = dds[128:128 + w * h * bits // 8]
        out.append((name, w, h, px if bits == 32 else _expand16(px, struct.unpack_from('<4I', dds, 92))))
    return out


def _expand16(px, masks):
    """16-bit pixels (DDS masks R, G, B, A, e.g. 4444) -> RGBA8 (the Switch page is RGBA8; the game reads the format)."""
    import numpy as np
    v = np.frombuffer(px, '<u2').astype(np.uint32)
    out = np.empty((len(v), 4), np.uint8)
    for k, m in enumerate(masks):
        if not m:
            out[:, k] = 255
            continue
        shift = (m & -m).bit_length() - 1
        out[:, k] = ((v & m) >> shift) * 255 // (m >> shift)
    return out.tobytes()


def to_switch_pages(pc_tpc, template_of):
    """Switch .tpc for a PC .tpc with any number of pages; template_of(w, h) = a one-page retail Switch .tpc of that size
    (its XTX holds the header fields). LCD1-compressed when the PC file was."""
    pages = []
    for name, w, h, px in pc_pages(pc_tpc):
        t = bytearray(unlcd1(template_of(w, h)))
        hdr = struct.unpack_from('<I', t, 8)[0]
        off, size, tw, th = _xtx_image(t)
        t[off:off + w * h * 4] = swizzle(_flip(px, w, h), w, h)
        tsize = struct.unpack_from('<I', t, 0x98)[0]   # the template's exact XTX length (the file pads to 16)
        pages.append((name.rsplit('.', 1)[0] + '.xtx', bytes(t[hdr:hdr + tsize])))
    hsize = (0x10 + 0x8C * len(pages) + 0xF) & ~0xF
    head = bytearray(hsize)
    struct.pack_into('<4sIII', head, 0, b'2NBF', len(pages), hsize, 0x10)
    off = 0
    for k, (name, x) in enumerate(pages):
        e = 0x10 + 0x8C * k
        head[e:e + 0x80] = name.encode('ascii')[:0x7F].ljust(0x80, b'\0')
        struct.pack_into('<QI', head, e + 0x80, off, len(x))
        off += (len(x) + 0xF) & ~0xF
    out = bytes(head) + b''.join(x + b'\0' * (-len(x) % 16) for _, x in pages)
    return lcd1(out) if pc_tpc[:4] == b'LCD1' else out


def sized_template(template, w, h):
    """a one-page RGBA8 template of another size, from a retail one: texture info (size, width, height, slice size,
    block height log2) and the image block size changed; image zeroed. Only sizes that swizzle without padding."""
    t = bytearray(unlcd1(template))
    off, size, _, _ = _xtx_image(t)
    new = w * h * 4
    bh = _block_height(h)
    assert (w * 4) % GOB_W == 0 and h % (bh * GOB_H) == 0, f'{w}x{h} would need block-linear padding'
    hdr = struct.unpack_from('<I', t, 8)[0]
    p = hdr + struct.unpack_from('<I', t, hdr + 4)[0]
    while t[p:p + 4] == b'HBvN':
        bsize, dsize, doff = struct.unpack_from('<IQQ', t, p + 4)
        btype, data = struct.unpack_from('<I', t, p + 0x18)[0], p + doff
        if btype == 2:
            struct.pack_into('<Q', t, data, new)
            struct.pack_into('<II', t, data + 0x0C, w, h)
            struct.pack_into('<I', t, data + 0x24, new)
            struct.pack_into('<I', t, data + 0x6C, bh.bit_length() - 1)
        elif btype == 3:
            struct.pack_into('<Q', t, p + 8, new)
            t[data:data + dsize] = bytes(new)
            break
        p = data + dsize
    struct.pack_into('<I', t, 0x98, struct.unpack_from('<I', t, 0x98)[0] + new - size)
    return bytes(t)


def to_switch(pc_tpc, template_tpc, name):
    """Switch .tpc (LCD1) with the PC file's pixels, laid out like `template_tpc` (same size)."""
    w, h, px = dds_pixels(pc_tpc)
    t = bytearray(unlcd1(template_tpc))
    off, size, tw, th = _xtx_image(t)
    if (tw, th) != (w, h):
        raise ValueError(f'template is {tw}x{th}, texture {w}x{h}')
    t[off:off + w * h * 4] = swizzle(_flip(px, w, h), w, h)
    page = name.encode('ascii')[:0x7F]
    t[0x10:0x90] = page.ljust(0x80, b'\0')
    return lcd1(bytes(t))
