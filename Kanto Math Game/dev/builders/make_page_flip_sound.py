"""Makes assets/audio/sounds/page_flip.wav: the Journal's page turn (12-14), our own sound, no recording used.
A paper "fwip": bright noise swelling and falling while its pitch sweeps (the leaf passing through the air),
a few crackles (the paper bending), then a soft low thump as it lands. Pure Python, so it runs anywhere.
    python dev/builders/make_page_flip_sound.py"""
import math
import random
import struct
import wave

RATE, LEN = 22050, 0.42
rnd = random.Random(14)
n = int(RATE * LEN)
out, lp, hp_prev, hp = [], 0.0, 0.0, 0.0
crackles = sorted(rnd.uniform(0.04, 0.26) for _ in range(7))
for i in range(n):
    t = i / RATE
    white = rnd.uniform(-1, 1)
    a = 0.12 + 0.5 * min(1, t / 0.18)            # the filter opens as the leaf speeds up, then closes
    a = a if t < 0.18 else max(0.08, a - (t - 0.18) * 2.2)
    lp += a * (white - lp)                        # (one-pole low-pass)
    hp = 0.92 * (hp + lp - hp_prev)               # (and a high-pass: no rumble)
    hp_prev = lp
    env = math.sin(math.pi * min(1, t / 0.3)) ** 1.6 if t < 0.3 else 0
    v = hp * env * 0.9
    for c in crackles:                            # the paper bending
        if 0 <= t - c < 0.006:
            v += rnd.uniform(-1, 1) * 0.35 * (1 - (t - c) / 0.006)
    if t >= 0.27:                                 # landing: a soft thump
        k = t - 0.27
        v += 0.35 * math.sin(2 * math.pi * 95 * k) * math.exp(-k * 40) + 0.12 * white * math.exp(-k * 90)
    out.append(max(-1, min(1, v)))
peak = max(abs(v) for v in out) or 1
with wave.open("assets/audio/sounds/page_flip.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(v / peak * 0.8 * 32767)) for v in out))
print("page_flip.wav:", n, "samples")
