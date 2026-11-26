"""Smaller fighter .bin files for the add-on and the fighter pack (2026-11-15, size test: output/size_tricks_20261115).

Build side only: install-addon unpacks with the author's own source/packblob.py (DZ-BT12.1.1+), because every chunk is
a complete xz stream that carries its own filter chain.

  relayout   one copy of each identical file (the json rows of a duplicate point at the first copy: the author's
             installer reads by offset) and the voices moved to the end, grouped by channel count; every file is
             checked against its sha256 on the way
  pack       packblob's format (32 MB xz streams, CRC-32 per chunk + whole file), but a chunk never spans two regions,
             and voice chunks get xz's delta filter over their 16-bit frames (65.7 % of the WAV vs 73.6 % plain)

addon_pack.pack_bin(base, rel, author_source) -> package-style "packed" entry; writes <base>.bin.xz, removes <base>.bin
"""
import hashlib
import json
import os
import struct
import sys
import zlib
from concurrent.futures import ThreadPoolExecutor

CHUNK = 32 << 20


def wav_channels(head):
    """channels of a 16-bit PCM WAV (its header bytes), else 0"""
    if head[:4] != b"RIFF" or head[8:12] != b"WAVE":
        return 0
    i = 12
    while i + 24 <= len(head):
        cid, n = head[i:i + 4], struct.unpack_from("<I", head, i + 4)[0]
        if cid == b"fmt ":
            tag, ch, _, _, _, bits = struct.unpack_from("<HHIIHH", head, i + 8)
            return ch if tag == 1 and bits == 16 and ch in (1, 2) else 0
        i += 8 + n + (n & 1)
    return 0


def wav_parts(data):
    """(bytes before the samples, the 16-bit PCM samples, bytes after them, channels, rate) of a WAV, else None"""
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return None
    i, fmt = 12, None
    while i + 8 <= len(data):
        cid, n = data[i:i + 4], struct.unpack_from("<I", data, i + 4)[0]
        if cid == b"fmt " and i + 24 <= len(data):
            tag, ch, rate, _, _, bits = struct.unpack_from("<HHIIHH", data, i + 8)
            fmt = (tag, ch, rate, bits)
        elif cid == b"data":
            start, end = i + 8, min(i + 8 + n, len(data))
            if not fmt or fmt[0] != 1 or fmt[3] != 16 or fmt[1] not in (1, 2) or end == start or (end - start) % (2 * fmt[1]):
                return None
            return data[:start], data[start:end], data[end:], fmt[1], fmt[2]
        i += 8 + n + (n & 1)
    return None


def flac_encode(base):
    """1.8.9 (user 2026-11-16: "whatever will gain the best"; size test output/size_tricks_20261115: voices FLAC 56 % vs LZMA 66 %):
    every 16-bit PCM WAV of <base>.bin -> FLAC in <base>.flac, decoded again and compared sample for sample (a WAV that does not
    come back exact stays in the .bin). Its json row gets offset -1 and json "flac" lists [sha256, offset, size, header hex,
    trailer hex] once per distinct WAV; addon_install.flac_restore rebuilds the exact bytes. Returns (WAVs moved, MB saved)."""
    import io
    import numpy as np
    import soundfile as sf
    idx = json.load(open(base + ".json", encoding="utf-8"))
    store, moved, raw = {}, 0, 0
    with open(base + ".bin", "rb") as f, open(base + ".flac", "wb") as out:
        for row in idx["files"]:
            if row[1] < 0 or not row[0].lower().endswith(".wav"):
                continue
            if row[3] not in store:
                f.seek(row[1])
                parts = wav_parts(f.read(row[2]))
                if parts is None:
                    continue
                head, pcm, tail, ch, rate = parts
                buf = io.BytesIO()
                sf.write(buf, np.frombuffer(pcm, "<i2").reshape(-1, ch), rate, format="FLAC", subtype="PCM_16")
                fl = buf.getvalue()              # not buf.tell(): libsndfile seeks back to finish the header
                back, _ = sf.read(io.BytesIO(fl), dtype="int16", always_2d=True)
                if back.astype("<i2").tobytes() != pcm:
                    continue
                store[row[3]] = [row[3], out.tell(), len(fl), head.hex(), tail.hex()]
                out.write(fl)
                raw += row[2]
            row[1] = -1
            moved += 1
    idx["flac"] = list(store.values())
    with open(base + ".json", "w", encoding="utf-8") as j:
        json.dump(idx, j, ensure_ascii=False, indent=1)
        j.write("\n")
    if not store:
        os.remove(base + ".flac")
    return moved, (raw - (os.path.getsize(base + ".flac") if store else 0)) / 2**20


def relayout(base):
    """Rewrite <base>.bin / <base>.json deduplicated and grouped; returns [(start, end, delta)] regions of the new .bin."""
    idx = json.load(open(base + ".json", encoding="utf-8"))
    groups = {0: [], 2: [], 4: []}                      # delta 0 = art, lips and odd WAVs; 2 = mono, 4 = stereo voices
    with open(base + ".bin", "rb") as f:
        for row in idx["files"]:
            if row[1] < 0:
                continue
            f.seek(row[1])
            ch = wav_channels(f.read(64)) if row[0].lower().endswith(".wav") else 0
            groups[2 * ch].append(row)
    seen, regions = {}, []
    with open(base + ".bin", "rb") as f, open(base + ".bin.new", "wb") as out:
        for delta in (0, 2, 4):
            start = out.tell()
            if delta == 0:
                for k, (at, size) in sorted(idx["lips"].items(), key=lambda kv: kv[1][0]):
                    f.seek(at)
                    idx["lips"][k] = [out.tell(), size]
                    out.write(f.read(size))
            for row in sorted(groups[delta], key=lambda r: r[1]):
                if row[3] in seen:
                    row[1] = seen[row[3]]
                    continue
                f.seek(row[1])
                data = f.read(row[2])
                if hashlib.sha256(data).hexdigest() != row[3]:
                    sys.exit(f"{row[0]}: its bytes in {base}.bin do not match the json sha256")
                seen[row[3]] = row[1] = out.tell()
                out.write(data)
            if out.tell() > start:
                regions.append((start, out.tell(), delta))
    os.replace(base + ".bin.new", base + ".bin")
    with open(base + ".json", "w", encoding="utf-8") as j:
        json.dump(idx, j, ensure_ascii=False, indent=1)
        j.write("\n")
    return regions


def pack(base, regions, packblob, threads=4):
    """<base>.bin -> <base>.bin.xz; packblob's entry (without 'file'). threads <= 4: lzma 9 compressors take ~700 MB each."""
    starts = [(a, min(a + CHUNK, end), delta) for begin, end, delta in regions for a in range(begin, end, CHUNK)]

    def work(job):
        a, b, delta = job
        with open(base + ".bin", "rb") as f:
            f.seek(a)
            raw = f.read(b - a)
        import lzma
        return lzma.compress(raw, format=lzma.FORMAT_XZ, check=lzma.CHECK_NONE, filters=packblob.filters(delta)), len(raw), zlib.crc32(raw)

    chunks = []
    with open(base + ".bin.xz.tmp", "wb") as out, ThreadPoolExecutor(threads) as pool:
        for xz, n, crc in pool.map(work, starts):
            out.write(xz)
            chunks.append([len(xz), n, crc])
    os.replace(base + ".bin.xz.tmp", base + ".bin.xz")
    return {"size": os.path.getsize(base + ".bin"), "crc": packblob.file_crc(base + ".bin"),
            "xz": os.path.getsize(base + ".bin.xz"), "chunks": chunks}


def pack_bin(base, rel, author_source):
    """Dedup + regroup + pack <base>.bin; check the .xz unpacks to it with packblob.unpack; remove the .bin.
    rel = the .bin's path from the package folder ("data/addon/chars/chars_addon.bin"). Returns {rel: entry}."""
    sys.path.insert(0, str(author_source))
    import packblob
    before = os.path.getsize(base + ".bin")
    moved, saved = flac_encode(base)
    if moved:
        print(f"{os.path.basename(base)}: {moved} WAV files as FLAC ({saved:.0f} MB smaller before LZMA), exact", flush=True)
    regions = relayout(base)
    entry = pack(base, regions, packblob)
    entry["file"] = rel + ".xz"
    check = base + ".bin.check"
    packblob.unpack(base + ".bin.xz", check, entry)            # raises on any chunk / CRC / size mismatch
    if packblob.file_crc(check) != entry["crc"]:
        sys.exit(f"{base}.bin.xz does not unpack to the file it was made from")
    os.remove(check)
    os.remove(packblob.stamp_path(check))
    os.remove(base + ".bin")
    print(f"{os.path.basename(base)}.bin {before / 2**20:.0f} MB -> {entry['size'] / 2**20:.0f} MB deduplicated -> "
          f"{entry['xz'] / 2**20:.0f} MB packed ({len(entry['chunks'])} chunks)")
    return {rel: entry}


if __name__ == "__main__":
    # self check on a copy: python -X utf8 addon_pack.py <base without .bin> <author source dir>
    print(json.dumps(pack_bin(sys.argv[1], "data/test.bin", sys.argv[2])[ "data/test.bin"]["xz"]))
