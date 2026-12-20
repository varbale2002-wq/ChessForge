"""Generates the simple .wav sounds used by the app (no license issues)."""

import math
import random
import struct
import wave
from pathlib import Path

RATE = 44100
OUT = Path("src/chessforge/resources/sounds")


def tone(freq, dur, vol=0.6, noise=0.0, decay=8.0):
    samples = []
    for i in range(int(RATE * dur)):
        t = i / RATE
        env = math.exp(-decay * t / dur)
        wave_part = math.sin(2 * math.pi * freq * t) * (1 - noise)
        samples.append((wave_part + random.uniform(-1, 1) * noise) * env * vol)
    return samples


def gap(dur):
    return [0.0] * int(RATE * dur)


def save(name, samples):
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(
            b"".join(struct.pack("<h", int(max(-1, min(1, x)) * 32767)) for x in samples)
        )


if __name__ == "__main__":
    save("move", tone(180, 0.09, 0.7, 0.35, 7))
    save("capture", tone(140, 0.14, 0.9, 0.6, 6))
    save("check", tone(660, 0.08, 0.5, 0, 5) + tone(880, 0.14, 0.5, 0, 5))
    save("castle", tone(180, 0.09, 0.7, 0.35, 7) + gap(0.05) + tone(200, 0.09, 0.7, 0.35, 7))
    save("wrong", tone(110, 0.25, 0.6, 0.1, 3))
    save("correct", tone(523, 0.09, 0.5, 0, 5) + tone(784, 0.16, 0.5, 0, 5))
    print("Hazırdır:", OUT)
