"""Synthesize the block's air-raid siren: python make_siren.py

A motor siren is a rotor that chops the air: the pitch and the loudness follow its speed, so it
howls up when the motor is switched on and sinks when it is off. Three of them sound here, one near
and two far off, slightly out of tune with each other, in an echoing courtyard.

Writes 42.0/media/sound/khrusch_siren.ogg (mono, so the game can place it). Needs numpy and ffmpeg;
the result is kept in git, so nobody else has to run this.
"""
import os
import subprocess
import wave

import numpy as np

RATE = 44100
SECONDS = 52
TOP = 435.0                      # Hz at full speed
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "ProjectKhrusch", "42.0", "media", "sound", "khrusch_siren.ogg")


def rotor(top, start, seed, cycles=5, on=(4.6, 3.4), off=2.9, tau_on=1.9, tau_off=4.6):
    """The speed of a siren, in Hz at its ports, for every sample. on: seconds under power in the
    first cycle and in the others."""
    rng = np.random.default_rng(seed)
    n = RATE * SECONDS
    power = np.zeros(n, bool)
    t = start
    for c in range(cycles):
        length = on[0] if c == 0 else on[1] + rng.uniform(-0.3, 0.3)
        power[int(t * RATE):int((t + length) * RATE)] = True
        t += length + off + rng.uniform(-0.3, 0.3)
    f, out = 0.0, np.zeros(n // 64 + 1)
    for i in range(len(out)):                         # one step every 64 samples
        target, tau = (top, tau_on) if power[min(i * 64, n - 1)] else (0.0, tau_off)
        f += (target - f) * 64 / RATE / tau
        out[i] = f
    return np.interp(np.arange(n), np.arange(len(out)) * 64, out)


def siren(speed, seed):
    """The sound of a rotor at that speed: a buzz rich in overtones, and the rush of the air."""
    rng = np.random.default_rng(seed)
    wobble = 1 + 0.0025 * np.sin(2 * np.pi * 5.3 * np.arange(len(speed)) / RATE)
    phase = 2 * np.pi * np.cumsum(speed * wobble) / RATE
    out = np.zeros(len(speed))
    for k in range(1, 19):
        f = k * speed
        horn = 0.45 + 1.0 * np.exp(-((f - 950) / 520) ** 2) + 0.55 * np.exp(-((f - 2100) / 700) ** 2)
        level = k ** -0.95 * (1.0 if k % 2 else 0.72) * horn * (f < 9000)
        out += level * np.sin(k * phase + rng.uniform(0, 2 * np.pi) * 0.35)
    air = rng.normal(size=len(speed)) * (0.5 + 0.5 * np.sin(phase)) * 0.10
    return (out + air) * (speed / TOP) ** 2.2


def filtered(x, low, high):
    """Keep the frequencies between low and high, with soft edges."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    keep = 1 / (1 + (f / high) ** 4) * (1 - 1 / (1 + (f / low) ** 4))
    return np.fft.irfft(np.fft.rfft(x) * keep, len(x))


def courtyard(x, seed=5):
    """Echoes off concrete walls, then a long dull tail."""
    rng = np.random.default_rng(seed)
    n = int(3.6 * RATE)
    t = np.arange(n) / RATE
    tail = filtered(rng.normal(size=n) * np.exp(-t / 0.85), 150, 2200)
    tail *= 0.030
    tail[0] = 1.0
    for at, level in ((0.14, 0.34), (0.29, 0.26), (0.47, 0.20), (0.83, 0.13), (1.31, 0.08)):
        tail[int(at * RATE)] += level
    size = len(x) + n
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(tail, size), size)[:len(x)]


def main():
    near = siren(rotor(TOP, 0.2, 1), 1)
    far = filtered(siren(rotor(TOP * 0.965, 1.9, 2), 2), 80, 1500)
    farther = filtered(siren(rotor(TOP * 1.045, 3.1, 3), 3), 80, 900)
    mix = courtyard(near + 0.42 * far + 0.34 * farther)
    mix = filtered(mix, 70, 7000)
    end = np.clip((SECONDS - np.arange(len(mix)) / RATE) / 6, 0, 1)
    mix = np.tanh(1.3 * mix / np.abs(mix).max() * 1.6) * end ** 1.5
    mix *= 0.89 / np.abs(mix).max()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wav = OUT[:-4] + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((mix * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", OUT],
                   check=True)
    os.remove(wav)
    print(f"{os.path.normpath(OUT)}: {SECONDS} s, {os.path.getsize(OUT) // 1024} KB")


if __name__ == "__main__":
    main()
