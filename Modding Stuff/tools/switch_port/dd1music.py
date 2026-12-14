"""Switch add-on "DD2 DD1 Fight Music": Dear Days 1's fight tracks in place of Dear Days 2's, the PC option
"Fight Music: DD1" (fightmusic.c) as data. Turn the Eden add-on on / off instead of the option.
Each target BFSTM (v0.6.4, DSP-ADPCM, 44.1 kHz, blocks of 0x2000 bytes = 14336 samples) is rebuilt from the retail file
of the same name: same channel count and header layout; loop moved to a block boundary the way the retail files are
(audio after the loop start appended); volume 56 % (DD1 is mastered ~5 dB louder, as on PC). The DSP coefficients
come from a weighted k-means of each frame's best 2-tap predictor; dspenc.exe (dspenc.c, MSVC) encodes.
python -X utf8 dd1music.py [--out DIR] [--check]"""
import argparse, os, struct, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
DD1 = GAME / 'Modding Stuff/source/mods/shared/assets_extra/sound/bgm'
RETAIL = Path(r'F:/eden/user/dump/0100B6F01DAF6000/romfs/app/sound')   # portable Eden (2026-11-11)
B = 14336                     # samples per block
JINGLES = ('WINNER', 'LOSER')
VOLUME = 0.56
# Switch track -> DD1 track (fightmusic.c fm_dd1_of; FIGHT4 = DD1 FIGHT1 here, no random pick; track 3 = DD1 track 2)
MAP = {'FIGHT1': 'FIGHT1', 'FIGHT2': 'FIGHT2', 'FIGHT3': 'FIGHT3', 'FIGHT4': 'FIGHT1',
       'LAST_FIGHT': 'LAST_FIGHT', 'WINNER': 'WINNER', 'LOSER': 'LOSER'}
for nation in ('DRAGON', 'ANIMAL', 'DARKNESS', 'DEMONS', 'KNIGHT', 'FLOWER'):
    MAP.update({f'{nation}1': f'{nation}1', f'{nation}2': f'{nation}2', f'{nation}3': f'{nation}2'})


def read_wav(path):
    raw = path.read_bytes()
    loop, pos = None, 12
    while pos + 8 <= len(raw):
        cid, size = raw[pos:pos + 4], struct.unpack_from('<I', raw, pos + 4)[0]
        if cid == b'smpl' and struct.unpack_from('<I', raw, pos + 8 + 28)[0]:
            start, end = struct.unpack_from('<II', raw, pos + 8 + 36 + 8)
            loop = (start, end + 1)               # smpl end is inclusive
        pos += 8 + size + (size & 1)
    with wave.open(str(path)) as w:
        assert w.getsampwidth() == 2 and w.getframerate() == 44100, path
        pcm = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).astype(np.float64)
    return pcm, loop


def coefs(x):
    """8 predictor pairs (Q11) from a weighted k-means of each 14-sample frame's least-squares 2-tap predictor."""
    n = (len(x) - 2) // 14 * 14
    y, a, b = x[2:2 + n].reshape(-1, 14), x[1:1 + n].reshape(-1, 14), x[:n].reshape(-1, 14)
    r11, r22, r12 = (a * a).sum(1), (b * b).sum(1), (a * b).sum(1)
    r1, r2 = (a * y).sum(1), (b * y).sum(1)
    det = r11 * r22 - r12 * r12
    ok = det > 1e-3 * (r11 * r22 + 1)
    c = np.zeros((len(y), 2))
    c[ok, 0] = (r1[ok] * r22[ok] - r2[ok] * r12[ok]) / det[ok]
    c[ok, 1] = (r2[ok] * r11[ok] - r1[ok] * r12[ok]) / det[ok]
    c = np.clip(c, -15.9, 15.9)
    w = (y * y).sum(1) + 1.0
    rng = np.random.default_rng(1)
    cent = c[rng.choice(len(c), 8, replace=False, p=w / w.sum())]
    for _ in range(30):
        lab = ((c[:, None, :] - cent[None]) ** 2).sum(2).argmin(1)
        for k in range(8):
            m = lab == k
            if m.any():
                cent[k] = (c[m] * w[m, None]).sum(0) / w[m].sum()
    return np.clip(np.round(cent * 2048), -32768, 32767).astype('<i2')


def last_block_bytes(samples):
    full, rem = divmod(samples, 14)
    return full * 8 + (1 + (rem + 1) // 2 if rem else 0)


def build(name, src, tmp):
    # many Switch base-game BGM files are 5760-byte mono placeholders (the music is in the update, not in Eden's dump):
    # every track takes the layout of a real one (FIGHT1: stereo, looping); jingles do not loop
    tpl = (RETAIL / 'BGM_FIGHT1.dspadpcm.bfstm').read_bytes()
    si = 0x48 + struct.unpack_from('<i', tpl, 0x48 + 4)[0]
    ch, tloop = tpl[si + 2], name not in JINGLES
    pcm, loop = read_wav(src)
    pcm = pcm.mean(1, keepdims=True) if ch == 1 else (np.repeat(pcm, 2, 1) if pcm.shape[1] == 1 else pcm[:, :2])
    pcm = np.clip(np.round(pcm * VOLUME), -32768, 32767)
    if tloop and loop is None:
        loop = (0, len(pcm))
    ostart, oend = loop if tloop else (0, len(pcm))
    pcm = pcm[:oend]
    shift = (-ostart) % B if tloop else 0
    pcm = np.concatenate([pcm, pcm[ostart:ostart + shift]]) if shift else pcm
    total, ls = len(pcm), ostart + shift if tloop else 0
    nb = (total + B - 1) // B
    lsamp = total - (nb - 1) * B
    lsize = last_block_bytes(lsamp)
    lpad = (lsize + 0x1F) & ~0x1F
    chans = []
    for c in range(ch):
        x = pcm[:, c].astype('<i2')
        co = coefs(x.astype(np.float64))
        f = [tmp / f'{name}_{c}.{e}' for e in ('raw', 'coef', 'adpcm', 'ctx')]
        f[0].write_bytes(x.tobytes()); f[1].write_bytes(co.tobytes())
        subprocess.run([str(HERE / 'dspenc.exe'), *map(str, f), str(B), str(ls)], check=True)
        ad, ctx = f[2].read_bytes(), f[3].read_bytes()
        hist = struct.unpack_from(f'<{2 * nb}h', ctx)
        lps, lh1, lh2 = struct.unpack_from('<Hhh', ctx, 4 * nb)
        chans.append((co, ad, hist, (lps, lh1, lh2)))

    info = bytearray(tpl[0x40:0x40 + struct.unpack_from('<I', tpl, 0x40 + 4)[0]])
    s = si - 0x40
    info[s + 1] = 1 if tloop else 0
    struct.pack_into('<12I', info, s + 4, 44100, ls, total, nb, 0x2000, B, lsize, lsamp, lpad, 4, B,
                     struct.unpack_from('<I', info, s + 48)[0])
    struct.pack_into('<III', info, s + 68, ostart if tloop else 0, oend if tloop else total, 0)
    ct = 8 + struct.unpack_from('<i', info, 8 + 16 + 4)[0]
    for c, (co, ad, hist, lctx) in enumerate(chans):
        ci = ct + struct.unpack_from('<i', info, ct + 4 + 8 * c + 4)[0]
        dsp = ci + struct.unpack_from('<i', info, ci + 4)[0]
        info[dsp:dsp + 32] = co.tobytes()
        struct.pack_into('<Hhh Hhh H', info, dsp + 32, ad[0], 0, 0, *lctx, 0)

    seek = b''.join(struct.pack('<hh', *chans[c][2][2 * k:2 * k + 2]) for k in range(nb) for c in range(ch))
    seek = b'SEEK' + struct.pack('<I', 0) + seek
    seek += b'\0' * (-len(seek) % 0x20)
    seek = seek[:4] + struct.pack('<I', len(seek)) + seek[8:]
    data = bytearray()
    for k in range(nb):
        for c in range(ch):
            blk = chans[c][1][k * 0x2000:(k + 1) * 0x2000]
            data += blk + b'\0' * ((0x2000 if k < nb - 1 else lpad) - len(blk))
    data = b'DATA' + struct.pack('<I', 0x20 + len(data)) + b'\0' * 0x18 + bytes(data)

    head = bytearray(tpl[:0x40])
    offs = [0x40, 0x40 + len(info), 0x40 + len(info) + len(seek)]
    for k, (o, z) in enumerate(zip(offs, (len(info), len(seek), len(data)))):
        struct.pack_into('<II', head, 0x14 + 12 * k + 4, o, z)
    struct.pack_into('<I', head, 0xC, 0x40 + len(info) + len(seek) + len(data))
    return bytes(head) + bytes(info) + seek + data, (ch, total, ls, shift)


def decode(blob, ch_index, count):
    """reference DSP decode of the first `count` samples of one channel (self-check)"""
    si = 0x48 + struct.unpack_from('<i', blob, 0x48 + 4)[0]
    ch = blob[si + 2]
    info_end = 0x40 + struct.unpack_from('<I', blob, 0x44)[0]
    ct = 0x48 + struct.unpack_from('<i', blob, 0x48 + 16 + 4)[0]
    ci = ct + struct.unpack_from('<i', blob, ct + 4 + 8 * ch_index + 4)[0]
    co = struct.unpack_from('<16h', blob, ci + struct.unpack_from('<i', blob, ci + 4)[0])
    data = struct.unpack_from('<I', blob, 0x14 + 24 + 4)[0] + 0x20
    out, h1, h2 = [], 0, 0
    for k in range(0, count, 14):
        blk, inb = divmod(k, B)
        off = data + blk * ch * 0x2000 + ch_index * 0x2000 + inb // 14 * 8
        ps = blob[off]
        p, sc = ps >> 4, ps & 15
        for j in range(14):
            nib = blob[off + 1 + j // 2] >> (4 if j % 2 == 0 else 0) & 15
            q = nib - 16 if nib >= 8 else nib
            y = max(-32768, min(32767, (co[2 * p] * h1 + co[2 * p + 1] * h2 + ((q << sc) << 11) + 1024) >> 11))
            out.append(y); h2, h1 = h1, y
    return np.array(out[:count], np.float64)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', default=str(GAME / 'Modding Stuff/output/switch/DD2 DD1 Fight Music'))
    p.add_argument('--check', action='store_true', help='decode the start of each track and print its SNR')
    a = p.parse_args()
    out = Path(a.out) / 'romfs/app/sound'
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        for name, dd1 in MAP.items():
            blob, (ch, total, ls, shift) = build(name, DD1 / f'BGM_DD1_{dd1}.wav', Path(t))
            (out / f'BGM_{name}.dspadpcm.bfstm').write_bytes(blob)
            line = f'BGM_{name} <- DD1 {dd1}: {ch} ch, {total} samples, loop {ls} (+{shift}), {len(blob)} bytes'
            if a.check:
                pcm, _ = read_wav(DD1 / f'BGM_DD1_{dd1}.wav')
                ref = pcm.mean(1) if ch == 1 else pcm[:, 0]
                ref = np.clip(np.round(ref * VOLUME), -32768, 32767)[:44100]
                got = decode(blob, 0, len(ref))
                snr = 10 * np.log10((ref ** 2).sum() / max(((ref - got) ** 2).sum(), 1))
                line += f', SNR {snr:.1f} dB'
            print(line)


if __name__ == '__main__':
    main()
