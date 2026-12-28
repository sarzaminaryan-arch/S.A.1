#!/usr/bin/env python3
"""
Synthesize realistic, copyright-free chiclet laptop keyboard typing audio (48 kHz stereo WAV)
strictly synced to timeline cue intervals emitted by render_ranking_anim.mjs.

Usage:
  python3 tools/infographics/synth_laptop_typing.py --cues cues.json --out typing.wav
"""
import argparse
import json
import math
import random
import struct
import wave

SR = 48000


def clamp(x: float, lo: float = -1.0, hi: float = 1.0) -> float:
    return lo if x < lo else hi if x > hi else x


def make_keystroke(rng: random.Random, kind: str = "char") -> list[float]:
    """Generate one soft, delicate, high-pitched ultrabook/MacBook laptop key tap (mono float samples)."""
    if kind == "enter":
        dur = 0.052
        base_f0 = rng.uniform(430.0, 520.0)
        base_f1 = rng.uniform(220.0, 270.0)
        click_gain = rng.uniform(0.32, 0.44)
        body_gain = rng.uniform(0.16, 0.24)
        click_f = rng.uniform(3200.0, 4400.0)
    elif kind == "space":
        dur = 0.044
        base_f0 = rng.uniform(460.0, 550.0)
        base_f1 = rng.uniform(240.0, 295.0)
        click_gain = rng.uniform(0.24, 0.34)
        body_gain = rng.uniform(0.14, 0.21)
        click_f = rng.uniform(3400.0, 4600.0)
    else:
        dur = 0.034
        base_f0 = rng.uniform(540.0, 780.0)
        base_f1 = rng.uniform(290.0, 420.0)
        click_gain = rng.uniform(0.26, 0.42)
        body_gain = rng.uniform(0.09, 0.16)
        click_f = rng.uniform(4200.0, 6800.0)

    n = int(SR * dur)
    samples = [0.0] * n

    # Gentle high-pass + soft band-limited noise for airy, crisp scissor-switch tick
    lp1 = 0.0
    hp_prev_in = 0.0
    hp_prev_out = 0.0
    alpha_lp = min(0.88, (2.0 * math.pi * click_f) / SR)
    alpha_hp = 0.72

    # Subtle scissor-switch return tick (~18-26 ms later)
    bounce_i = int(SR * rng.uniform(0.018, 0.028)) if rng.random() < 0.38 else -1
    phase = 0.0
    phase2 = 0.0
    res_f = rng.uniform(2200.0, 3400.0)

    for i in range(n):
        t = i / SR

        # 1) Delicate high-pitched keycap tap (softer attack, crisp fast decay)
        raw = rng.uniform(-1.0, 1.0)
        lp1 += alpha_lp * (raw - lp1)
        hp = alpha_hp * (hp_prev_out + lp1 - hp_prev_in)
        hp_prev_in = lp1
        hp_prev_out = hp
        env_click = math.exp(-t / 0.0022) * (1.0 - math.exp(-t / 0.00075))
        click = hp * env_click * click_gain * 1.45

        # 2) Very light plastic key-dome body (higher pitch, minimal low-end thump)
        freq = base_f1 + (base_f0 - base_f1) * math.exp(-t / 0.0045)
        phase += 2.0 * math.pi * freq / SR
        env_body = math.exp(-t / (0.008 if kind == "char" else 0.011)) * (1.0 - math.exp(-t / 0.0010))
        body = math.sin(phase) * env_body * body_gain

        # 3) Subtle airy chiclet sparkle overtone
        phase2 += 2.0 * math.pi * res_f / SR
        env_res = math.exp(-t / 0.0038)
        res = math.sin(phase2) * env_res * 0.09 * click_gain

        s = click + body + res

        # 4) Soft tiny key-up return tick
        if bounce_i > 0 and i >= bounce_i:
            tb = (i - bounce_i) / SR
            if tb < 0.009:
                env_b = math.exp(-tb / 0.0015) * (1.0 - math.exp(-tb / 0.0004))
                s += rng.uniform(-0.28, 0.28) * env_b * 0.24 * click_gain

        samples[i] = s

    return samples


def mix_at(buf_l: list[float], buf_r: list[float], start_s: float, mono: list[float], gain: float, pan: float) -> None:
    """Pan in [-1..+1] using constant-power curve."""
    idx0 = int(round(start_s * SR))
    theta = (clamp(pan, -1.0, 1.0) + 1.0) * (math.pi / 4.0)
    gl = math.cos(theta) * gain
    gr = math.sin(theta) * gain
    n_total = len(buf_l)
    for i, s in enumerate(mono):
        j = idx0 + i
        if 0 <= j < n_total:
            buf_l[j] += s * gl
            buf_r[j] += s * gr


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cues", required=True, help="JSON file with {duration, seed, events: [{start, end, chars, label, enter}]}")
    ap.add_argument("--out", required=True, help="Output stereo 48kHz WAV path")
    args = ap.parse_args()

    meta = json.loads(open(args.cues, "r", encoding="utf-8").read())
    duration = float(meta["duration"])
    rng = random.Random(int(meta.get("seed", 42)))

    n_samples = int(math.ceil(duration * SR))
    buf_l = [0.0] * n_samples
    buf_r = [0.0] * n_samples

    key_count = 0
    for ev in meta.get("events", []):
        t0 = float(ev["start"])
        t1 = float(ev["end"])
        span = max(0.08, t1 - t0)
        text = str(ev.get("text", ""))
        # Pick realistic typing density inside the visual wipe duration (~9-16 keys/sec)
        raw_chars = max(4, min(28, int(ev.get("chars", len(text) or 10))))
        max_keys = max(4, int(round(span * 14.5)))
        min_keys = max(3, int(round(span * 9.5)))
        n_keys = max(min_keys, min(max_keys, raw_chars))
        step = span / max(1, n_keys)

        # Build key type sequence with realistic spaces
        kinds = []
        for k in range(n_keys):
            if k > 1 and k < n_keys - 1 and (k % 5 == 0 and rng.random() < 0.72):
                kinds.append("space")
            else:
                kinds.append("char")

        for k, kind in enumerate(kinds):
            jitter = rng.uniform(-0.18 * step, 0.18 * step) if k > 0 else 0.0
            ts = max(t0, min(t1 - 0.03, t0 + k * step + jitter))
            pan = rng.uniform(-0.42, 0.42)
            gain = rng.uniform(0.76, 1.04)
            mix_at(buf_l, buf_r, ts, make_keystroke(rng, kind), gain, pan)
            key_count += 1

        # Soft Enter key tap right as each block finishes typing (before the 1.0s-1.5s pause)
        if ev.get("enter", True):
            mix_at(buf_l, buf_r, min(duration - 0.08, t1 + 0.008), make_keystroke(rng, "enter"), 0.88, 0.34)
            key_count += 1

    # Normalize cleanly to -3.0 dBFS peak (0.708) with subtle soft-clip safety
    peak = max(max(abs(x) for x in buf_l), max(abs(x) for x in buf_r), 1e-6)
    target = 0.72
    scale = target / peak

    pcm = bytearray(n_samples * 4)
    for i in range(n_samples):
        sl = math.tanh(buf_l[i] * scale * 1.08) / math.tanh(1.08)
        sr = math.tanh(buf_r[i] * scale * 1.08) / math.tanh(1.08)
        il = int(max(-32767, min(32767, round(sl * 32767.0))))
        ir = int(max(-32767, min(32767, round(sr * 32767.0))))
        struct.pack_into("<hh", pcm, i * 4, il, ir)

    with wave.open(args.out, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm)

    print(f"AUDIO: {args.out} | {duration:.2f}s | {key_count} keystrokes | 48kHz stereo WAV")


if __name__ == "__main__":
    main()
