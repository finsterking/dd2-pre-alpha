"""Transcribe the Vanguard ZERO voice lines with faster-whisper on the GPU.

  python -X utf8 zero_voice_transcribe.py VOICES OUT.csv [--task translate] [--model large-v3] [--only "101 Aichi"] [--limit N]

Appends one row per file (rel path, text, avg_logprob, no_speech_prob) and skips rows already in OUT.csv,
so a stopped run picks up where it left off.
"""
import argparse, csv, glob, os, site, sys

# ctranslate2 needs the cuBLAS / cuDNN DLLs from the nvidia-* pip packages
for sp in site.getsitepackages() + [site.getusersitepackages()]:
    for b in glob.glob(os.path.join(sp, 'nvidia', '*', 'bin')):
        os.add_dll_directory(b)
        os.environ['PATH'] = b + os.pathsep + os.environ['PATH']

import subprocess
import numpy as np
from faster_whisper import WhisperModel


def load(path):
    """ffmpeg decode to 16 kHz mono; the installed PyAV is too new for faster-whisper's own decoder."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

MODELS = r'F:\Buzz\Cache\models\faster-whisper'


def main():
    a = argparse.ArgumentParser()
    a.add_argument('voices'); a.add_argument('out')
    a.add_argument('--task', default='transcribe'); a.add_argument('--model', default='large-v3-turbo')
    a.add_argument('--only', default=''); a.add_argument('--limit', type=int, default=0)
    a.add_argument('--shard', default='0/1', help='i/n: this worker takes every n-th file, writes OUT.i.csv')
    a.add_argument('--batch', type=int, default=16)
    a.add_argument('--list', default='', help='text file of relative paths to restrict the run to')
    o = a.parse_args()
    files = sorted(os.path.relpath(os.path.join(d, f), o.voices).replace(os.sep, '/')
                   for d, _, fs in os.walk(o.voices) for f in fs if f.endswith('.ogg'))
    files = [f for f in files if f.startswith(o.only)]
    if o.list:  # only these files (one clip per distinct Japanese line)
        keep = set(open(o.list, encoding='utf-8').read().splitlines())
        files = [f for f in files if f in keep]
    done = set()
    base = os.path.splitext(o.out)[0]
    for part in glob.glob(base + '.csv') + glob.glob(base + '.*.csv'):  # rows from earlier runs and every shard
        done |= {r[0] for r in csv.reader(open(part, encoding='utf-8')) if r}
    k, n = map(int, o.shard.split('/'))
    todo = [f for f in files if f not in done][k::n][:o.limit or None]
    out = o.out if n == 1 else f'{base}.{k}.csv'
    print(f'{len(files)} files, {len(done)} done, {len(todo)} to do', flush=True)
    model = WhisperModel(o.model, device='cuda', compute_type='float16', download_root=MODELS)
    from concurrent.futures import ThreadPoolExecutor
    pool = ThreadPoolExecutor(2)  # decode ahead so the GPU never waits on ffmpeg

    def ahead(depth=16):  # bounded: pool.map would decode every file into RAM at once
        from collections import deque
        q = deque()
        for f in todo:
            q.append(pool.submit(load, os.path.join(o.voices, f)))
            if len(q) > depth:
                yield q.popleft().result()
        while q:
            yield q.popleft().result()
    audio = ahead()

    def one(wav):  # clips over 30 s: the normal path, which windows them
        segs, _ = model.transcribe(wav, language='ja', task=o.task, beam_size=5,
                                   condition_on_previous_text=False, vad_filter=False)
        segs = list(segs)
        sep = '' if o.task == 'transcribe' else ' '
        return (sep.join(s.text.strip() for s in segs), min((s.avg_logprob for s in segs), default=0.0),
                max((s.no_speech_prob for s in segs), default=1.0))

    from faster_whisper.tokenizer import Tokenizer
    import ctranslate2
    tok = Tokenizer(model.hf_tokenizer, True, task=o.task, language='ja')
    prompt = list(tok.sot_sequence) + [tok.no_timestamps]
    fe = model.feature_extractor

    def batch(wavs):
        """One GPU call for many short clips: whisper pads every clip to a 30 s window anyway."""
        mels = [fe(w)[:, :3000] for w in wavs]
        feats = np.stack([np.pad(m, ((0, 0), (0, 3000 - m.shape[1]))) for m in mels]).astype(np.float32)
        res = model.model.generate(ctranslate2.StorageView.from_array(feats), [prompt] * len(wavs), beam_size=5,
                                   return_scores=True, return_no_speech_prob=True, max_length=224,  # 448 let a looping shout run the GPU out of memory
                                   suppress_blank=True, suppress_tokens=[-1])
        return [(tok.decode(r.sequences_ids[0]).strip(), r.scores[0], r.no_speech_prob) for r in res]

    with open(out, 'a', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        pending = []

        def flush_batch():
            short = [(f, x) for f, x in pending if len(x) <= 30 * 16000]
            got = dict(zip([f for f, _ in short], batch([x for _, x in short]) if short else []))
            for f, x in pending:
                text, lp, ns = got[f] if f in got else one(x)
                w.writerow([f, text, f'{lp:.2f}', f'{ns:.2f}'])
            pending.clear()
            fh.flush()

        for i, (f, wav) in enumerate(zip(todo, audio), 1):
            pending.append((f, wav))
            if len(pending) == o.batch:
                flush_batch()
            if i % 1000 == 0:
                print(f'{i}/{len(todo)}', flush=True)
        if pending:
            flush_batch()
    print('finished', flush=True)


if __name__ == '__main__':
    main()
