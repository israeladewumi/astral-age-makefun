#!/usr/bin/env python3
"""Synthesise the original New Age soundtrack for 'Astral Age' (v2).

Pure numpy synthesis, no samples. 56 seconds to match the eight
7-second shots: synth pads over Am9 - Fmaj7 - Cmaj9 - G6 (14 s each),
a bell arpeggio, a shimmering high pad in the last two chords, a
low drone, and a soft chime swell as the gate opens (shots 6 and 8).
Writes build/audio.wav (44.1 kHz, 16-bit stereo).
"""

import os
import wave

import numpy as np

SR = 44100
DUR = 56.0
BUILD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")


def midi_freq(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def pad_chord(freqs, dur, sr=SR, shimmer=False):
    """Detuned harmonic pad through a one-pole lowpass, slow attack."""
    t = np.arange(int(dur * sr)) / sr
    out = np.zeros_like(t)
    for f in freqs:
        for detune in (-4.0, 0.0, 4.0):
            fd = f * 2.0 ** (detune / 1200.0)
            phase = 2 * np.pi * fd * t
            wave_sum = (np.sin(phase) + 0.5 * np.sin(2 * phase)
                        + 0.25 * np.sin(3 * phase) + 0.12 * np.sin(4 * phase))
            out += wave_sum
    if shimmer:
        # high octave sparkle, tremolo-gated
        for f in freqs[3:]:
            trem = 0.5 + 0.5 * np.sin(2 * np.pi * 0.37 * t + f)
            out += 0.18 * np.sin(2 * np.pi * f * 4.0 * t) * trem
    alpha = 0.08
    filt = np.zeros_like(out)
    acc = 0.0
    for i, v in enumerate(out):
        acc += alpha * (v - acc)
        filt[i] = acc
    env = np.minimum(1.0, t / 3.0) * np.minimum(1.0, (dur - t) / 3.0)
    env = np.clip(env, 0, 1) ** 1.5
    env *= 1.0 + 0.08 * np.sin(2 * np.pi * 0.11 * t)
    return filt * env / max(len(freqs), 1)


def bell(freq, dur=2.8, sr=SR):
    """Soft FM-ish bell: fundamental + inharmonic partials, long decay."""
    t = np.arange(int(dur * sr)) / sr
    env = np.exp(-t * 2.2)
    out = (np.sin(2 * np.pi * freq * t)
           + 0.45 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t * 3.5)
           + 0.2 * np.sin(2 * np.pi * freq * 5.4 * t) * np.exp(-t * 5.0))
    return out * env


def chime_swell(sr=SR, dur=6.0):
    """A rising cluster of bells for the gate opening."""
    t = np.arange(int(dur * sr)) / sr
    out = np.zeros_like(t)
    for k, m in enumerate([76, 79, 83, 88, 91]):
        seg = bell(midi_freq(m), dur=dur - k * 0.5)
        start = int(k * 0.45 * sr)
        out[start:start + len(seg)] += seg[:len(out) - start] * 0.5
    return out


def main():
    os.makedirs(BUILD, exist_ok=True)
    n = int(DUR * SR)
    mix = np.zeros((n, 2), dtype=np.float64)

    chords = [
        [45, 52, 57, 60, 64, 71],   # Am9
        [41, 48, 53, 57, 60, 64],   # Fmaj7
        [48, 55, 60, 64, 67, 74],   # Cmaj9
        [43, 50, 55, 59, 62, 64],   # G6
    ]
    chord_len = 14.0
    for ci, notes in enumerate(chords):
        freqs = [midi_freq(m) for m in notes]
        seg = pad_chord(freqs, chord_len + 2.0, shimmer=(ci >= 2))
        start = int(ci * chord_len * SR)
        end = min(n, start + len(seg))
        seg = seg[:end - start]
        mix[start:end, 0] += seg * 0.5
        delay = int(0.012 * SR)
        if end - start > delay:
            mix[start + delay:end, 1] += seg[:-delay] * 0.5

    t = np.arange(n) / SR
    drone = (np.sin(2 * np.pi * 55.0 * t) * 0.5
             + np.sin(2 * np.pi * 82.4 * t) * 0.3)
    drone *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.05 * t)
    mix[:, 0] += drone * 0.10
    mix[:, 1] += drone * 0.10

    rng = np.random.default_rng(7)
    arp_notes = [
        [69, 72, 76, 79, 83, 76, 72, 76],
        [65, 69, 72, 76, 79, 72, 69, 72],
        [72, 76, 79, 83, 86, 79, 76, 79],
        [71, 74, 79, 83, 86, 79, 74, 79],
    ]
    for ci, notes in enumerate(arp_notes):
        base = ci * chord_len
        for k, m in enumerate(notes):
            at = base + 1.2 + k * 1.55 + float(rng.random()) * 0.2
            seg = bell(midi_freq(m)) * 0.16
            start = int(at * SR)
            end = min(n, start + len(seg))
            pan = 0.35 + 0.3 * float(rng.random())
            mix[start:end, 0] += seg[:end - start] * (1 - pan)
            mix[start:end, 1] += seg[:end - start] * pan

    # gate chimes at shot 6 (35 s) and the finale (49 s)
    for at in (35.0, 49.0):
        seg = chime_swell() * 0.22
        start = int(at * SR)
        end = min(n, start + len(seg))
        mix[start:end, 0] += seg[:end - start]
        mix[start:end, 1] += seg[:end - start]

    fade_in = np.minimum(1.0, t / 2.5)
    fade_out = np.minimum(1.0, (DUR - t) / 3.5)
    mix *= (fade_in * fade_out)[:, None]
    mix = np.tanh(mix * 1.4)
    peak = np.max(np.abs(mix)) or 1.0
    mix *= 0.82 / peak

    pcm = (mix * 32767).astype(np.int16)
    path = os.path.join(BUILD, "audio.wav")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"wrote {path}: {DUR}s, peak {peak:.3f}")


if __name__ == "__main__":
    main()
