"""Added fighters' voices at the base game's loudness (user 2026-11-16: "they are quite loud compare to the base game character").
Measured 2026-11-16: base fight lines (characters 1-46) speak at a median -21.5 dBFS, the added fighters at -10 to -20 (most were
normalised to a 0 dB peak). One gain per fighter (its median line), so its lines keep their loudness against each other; only ever
lowered, never raised.

python -E -X utf8 voice_level.py   self check
"""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "donor_modtool"))
import fanchars  # noqa: E402

TARGET_DB = -21.5       # median speech level of the base game's fight lines
MIN_CUT_DB = 0.5        # closer than this: left as it is


def speech_db(wav):
    """Level of a line's speech in dBFS: the RMS of its 1024-sample blocks above -40 dB (pauses left out); None if silent / not PCM."""
    try:
        x, _ = fanchars.wav_pcm(wav)
    except (ValueError, TypeError, struct.error):
        return None
    x = x / 32768.0
    blk = x[:len(x) // 1024 * 1024].reshape(-1, 1024)
    r = np.sqrt((blk ** 2).mean(axis=1)) if len(blk) else np.zeros(0)
    r = r[r > 0.01]
    return 20 * np.log10(np.sqrt((r ** 2).mean())) if len(r) else None


def gain_db(wavs):
    """The cut (<= 0 dB) that brings this fighter's median line to TARGET_DB."""
    levels = [v for v in map(speech_db, wavs) if v is not None]
    if not levels:
        return 0.0
    g = TARGET_DB - float(np.median(levels))
    return g if g <= -MIN_CUT_DB else 0.0


def scale(wav, g):
    """The same WAV, its PCM samples times g dB (16- or 24-bit; every other chunk kept). Anything else comes back unchanged."""
    if not g:
        return wav
    b, i, bits = bytearray(wav), 12, None
    while i + 8 <= len(b):
        cid, sz = bytes(b[i:i + 4]), struct.unpack_from('<I', b, i + 4)[0]
        if cid == b'fmt ':
            tag, bits = struct.unpack_from('<H', b, i + 8)[0], struct.unpack_from('<H', b, i + 22)[0]
            if tag != 1 or bits not in (16, 24):
                return wav
        elif cid == b'data' and bits:
            k = 10 ** (g / 20)
            end = i + 8 + min(sz, len(b) - i - 8)
            if bits == 16:
                n = (end - i - 8) // 2 * 2
                v = np.frombuffer(bytes(b[i + 8:i + 8 + n]), '<i2').astype(np.float64)
                b[i + 8:i + 8 + n] = np.clip(np.round(v * k), -32768, 32767).astype('<i2').tobytes()
            else:
                n = (end - i - 8) // 3 * 3
                a = np.frombuffer(bytes(b[i + 8:i + 8 + n]), np.uint8).reshape(-1, 3).astype(np.int32)
                v = a[:, 0] | (a[:, 1] << 8) | (a[:, 2] << 16)
                v = np.where(v >= 1 << 23, v - (1 << 24), v)
                v = np.clip(np.round(v * k), -(1 << 23), (1 << 23) - 1).astype(np.int32) & 0xFFFFFF
                b[i + 8:i + 8 + n] = np.stack([v & 0xFF, (v >> 8) & 0xFF, v >> 16], axis=1).astype(np.uint8).tobytes()
            return bytes(b)
        i += 8 + sz + (sz & 1)
    return wav


def level(files):
    """{name: wav bytes} of one fighter -> the same, lowered to the base game's loudness. Returns (files, gain in dB)."""
    g = gain_db(files.values())
    return {k: scale(v, g) for k, v in files.items()}, g


if __name__ == "__main__":
    t = np.arange(48000) / 48000
    for bits in (16, 24):
        x = 0.9 * np.sin(2 * np.pi * 220 * t)                       # a loud line: about -4 dBFS
        if bits == 16:
            pcm = np.round(x * 32767).astype('<i2').tobytes()
        else:
            v = np.round(x * 8388607).astype(np.int32) & 0xFFFFFF
            pcm = np.stack([v & 0xFF, (v >> 8) & 0xFF, v >> 16], axis=1).astype(np.uint8).tobytes()
        w = (b'RIFF' + struct.pack('<I', 36 + len(pcm)) + b'WAVE' + b'fmt ' + struct.pack('<IHHIIHH', 16, 1, 1, 48000, 48000 * bits // 8,
             bits // 8, bits) + b'data' + struct.pack('<I', len(pcm)) + pcm)
        out, g = level({"a": w, "b": w})
        assert g < -10 and len(out["a"]) == len(w), g
        assert abs(speech_db(out["a"]) - TARGET_DB) < 0.1, speech_db(out["a"])
        quiet, g2 = level({"a": scale(w, -30)})                    # already quieter than the game: untouched
        assert g2 == 0 and quiet["a"] == scale(w, -30)
    assert scale(b"RIFF\0\0\0\0WAVEjunk", -6) == b"RIFF\0\0\0\0WAVEjunk"
    print("voice_level self check ok")
