/* DSP-ADPCM encoder for one channel (dd1music.py builds and calls it).
   usage: dspenc in.raw coefs.raw out.adpcm out.ctx block_samples loop_start
   in.raw: s16 samples; coefs.raw: 8 pairs of s16 (Q11). Each 14-sample frame tries every predictor and scale and keeps
   the one with the least squared error, encoding against the decoded history (as the hardware decodes).
   out.ctx: per block (s16 hist1, s16 hist2) before its first sample, then u16 ps, s16 hist1, s16 hist2 at loop_start. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int clamp16(int v) { return v < -32768 ? -32768 : v > 32767 ? 32767 : v; }

int main(int argc, char **argv)
{
    FILE *f;
    long n, frames, i;
    short *pcm, coef[16];
    unsigned char *out;
    int h1 = 0, h2 = 0, bs, ls, nb;
    short *hist;
    unsigned short loop_ps = 0;
    short loop_h1 = 0, loop_h2 = 0;
    if (argc != 7) { fprintf(stderr, "usage\n"); return 2; }
    bs = atoi(argv[5]); ls = atoi(argv[6]);
    f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); n = ftell(f) / 2; fseek(f, 0, SEEK_SET);
    pcm = calloc(n + 14, 2); fread(pcm, 2, n, f); fclose(f);
    f = fopen(argv[2], "rb"); fread(coef, 2, 16, f); fclose(f);
    frames = (n + 13) / 14;
    out = calloc(frames, 8);
    nb = (int)((n + bs - 1) / bs);
    hist = calloc(nb * 2 + 2, 2);
    for (i = 0; i < frames; i++) {
        long s0 = i * 14;
        int best_p = 0, best_s = 0, best_h1 = 0, best_h2 = 0, p, s, k;
        long long best_err = -1;
        unsigned char best_nib[14];
        if (s0 % bs == 0) { hist[(s0 / bs) * 2] = (short)h1; hist[(s0 / bs) * 2 + 1] = (short)h2; }
        for (p = 0; p < 8; p++) {
            for (s = 0; s < 12; s++) {
                int a1 = h1, a2 = h2;
                long long err = 0;
                unsigned char nib[14];
                for (k = 0; k < 14; k++) {
                    int pred = (coef[2 * p] * a1 + coef[2 * p + 1] * a2 + 1024) >> 11;
                    int x = s0 + k < n ? pcm[s0 + k] : 0, d = x - pred, q, y;
                    /* nearest nibble: d / 2^s rounded */
                    q = d >= 0 ? (d + (1 << s >> 1)) >> s : -((-d + (1 << s >> 1)) >> s);
                    if (q > 7) q = 7; if (q < -8) q = -8;
                    y = clamp16((coef[2 * p] * a1 + coef[2 * p + 1] * a2 + ((q << s) << 11) + 1024) >> 11);
                    nib[k] = (unsigned char)(q & 15);
                    err += (long long)(x - y) * (x - y);
                    if (best_err >= 0 && err >= best_err) break;
                    a2 = a1; a1 = y;
                }
                if (k == 14 && (best_err < 0 || err < best_err)) {
                    best_err = err; best_p = p; best_s = s; best_h1 = a1; best_h2 = a2;
                    memcpy(best_nib, nib, 14);
                }
            }
        }
        if (s0 <= ls && ls < s0 + 14) {   /* loop context: this frame's header, history before the loop sample */
            int a1 = h1, a2 = h2;
            loop_ps = (unsigned short)(best_p << 4 | best_s);
            for (k = 0; k < ls - s0; k++) {
                int q = best_nib[k] >= 8 ? best_nib[k] - 16 : best_nib[k];
                int y = clamp16((coef[2 * best_p] * a1 + coef[2 * best_p + 1] * a2 + ((q << best_s) << 11) + 1024) >> 11);
                a2 = a1; a1 = y;
            }
            loop_h1 = (short)a1; loop_h2 = (short)a2;
        }
        out[i * 8] = (unsigned char)(best_p << 4 | best_s);
        for (k = 0; k < 7; k++) out[i * 8 + 1 + k] = (unsigned char)(best_nib[2 * k] << 4 | best_nib[2 * k + 1]);
        h1 = best_h1; h2 = best_h2;
    }
    f = fopen(argv[3], "wb"); fwrite(out, 8, frames, f); fclose(f);
    f = fopen(argv[4], "wb"); fwrite(hist, 2, nb * 2, f);
    fwrite(&loop_ps, 2, 1, f); fwrite(&loop_h1, 2, 1, f); fwrite(&loop_h2, 2, 1, f); fclose(f);
    return 0;
}
