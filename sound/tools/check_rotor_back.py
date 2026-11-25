#!/usr/bin/env python3
"""Is the rotor still on its Paula channel after a pile of effects? (SPEC section 9, "rotor channel claim")

    python3 sound/tools/check_rotor_back.py build/agk/a500/chanclaim/audio.wav [FROM TO]

Reads an `agk test` / `agk run` audio.wav and its .marks. The rotor is the only thing in the recording (the
scenarios switch the music off: a 1 MB-chip machine would otherwise mix dog70 in), and it is a fixed
1200-sample loop, so while it plays the sound repeats exactly with the loop's period (101.5 ms on the deck,
shorter in the air as the pitch follows the speed): the normalised autocorrelation of every 0.3 s window,
searched at lags of 50-130 ms, is 0.97-1.0. A Paula channel that ptplayer gave an effect and left looping
the effect's samples (or its idle word) has 0.05-0.27. The check:

  1. the `idle`..`idle_end` windows (before any effect) pass: the recording really is the rotor, and
  2. every 0.3 s window between FROM and TO (default `after`..`after_end`, marks of tests/chanclaim.agk,
     a couple of seconds after the last effect) has an autocorrelation of at least 0.80 and between half
     and double the rms of the idle windows.

Measured on the build before the claim (a500, a1200 with M, 4 states): idle 0.97-1.00; after 0.05-0.20, rms
0.2-0.4 of the idle's (the channel looping the tail of a rumble). The harness's expect-sound can't tell the
two apart (both are audible): shown failing on that build first. Needs numpy.
"""
import sys
import wave

import numpy as np

AC_MIN = 0.80          # the rotor: 0.97-1.0 (a lost rotor: 0.05-0.27)
LAG_LO, LAG_HI = 0.050, 0.130   # s: the loop's period (101.5 ms landed; the air is faster, down to ~60 ms)
WINDOW = 0.3           # s


def load(path):
    w = wave.open(path)
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float)
    if w.getnchannels() > 1:
        x = x.reshape(-1, w.getnchannels()).mean(axis=1)
    return x, w.getframerate()


def loop_ac(c, sr):
    """The highest normalised autocorrelation of c at lags LAG_LO..LAG_HI, and the lag (s)"""
    c = c - c.mean()
    n = len(c)
    f = np.fft.rfft(c, 2 * n)
    ac = np.fft.irfft(f * np.conj(f))[:n]
    ac = ac / (ac[0] or 1.0)
    ac = ac / (1 - np.arange(n) / n)        # (fewer samples overlap at a long lag)
    a, b = int(LAG_LO * sr), int(LAG_HI * sr)
    k = a + int(np.argmax(ac[a:b]))
    return ac[k], k / sr


def windows(x, sr, a, b):
    step = int(sr * WINDOW)
    for i in range(a, b - step + 1, step):
        c = x[i:i + step]
        r, lag = loop_ac(c, sr)
        yield i / sr, r, lag, float(np.sqrt((c ** 2).mean()))


def main(argv):
    path = argv[1]
    x, sr = load(path)
    marks = {}
    for line in open(path + ".marks"):
        k, v = line.split()
        marks[k] = int(v)
    a, b = (argv[2], argv[3]) if len(argv) > 3 else ("after", "after_end")
    idle = list(windows(x, sr, marks["idle"], marks["idle_end"]))
    idle_rms = np.mean([w[3] for w in idle]) if idle else 0.0
    bad = 0
    for t, r, lag, rms in idle:
        ok = r >= AC_MIN
        bad += not ok
        print("%s idle  %5.1f s: loop autocorr %.2f at %5.1f ms, rms %5.0f" % ("ok  " if ok else "FAIL", t, r, lag * 1000, rms))
    n = 0
    for t, r, lag, rms in windows(x, sr, marks[a], marks[b]):
        ok = r >= AC_MIN and idle_rms * 0.5 <= rms <= idle_rms * 2.0
        n += 1
        bad += not ok
        print("%s after %5.1f s: loop autocorr %.2f at %5.1f ms, rms %5.0f (idle %5.0f)" % ("ok  " if ok else "FAIL", t, r, lag * 1000, rms, idle_rms))
    print("%d windows are not the rotor (of %d after the effects, %d before)" % (bad, n, len(idle)))
    return 1 if bad or not n or not idle else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
