"""
Synthesizes 5 copyright-free swear-censor SFX WAV samples into public/ew_sfx/
(48 kHz mono 16-bit PCM) so Radi can audition and pick a signature sound.
"""

import math
import struct
import wave
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "public" / "ew_sfx"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SR = 48000


def write_wav(name: str, samples: list[float]) -> Path:
    path = OUT_DIR / name
    peak = max((abs(s) for s in samples), default=1.0) or 1.0
    norm = min(1.0, 0.72 / peak)  # consistent comfortable headroom (~-3 dBFS peak max)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        data = struct.pack(
            f"<{len(samples)}h",
            *(max(-32767, min(32767, int(s * norm * 32767))) for s in samples),
        )
        wf.writeframes(data)
    print(f"[OK] {path.name:26s} | {len(samples)/SR*1000:5.0f} ms | {path.stat().st_size//1024:2d} KB")
    return path


def env_ad(t: float, dur: float, attack: float = 0.008, release: float = 0.04) -> float:
    if t < 0 or t > dur:
        return 0.0
    if t < attack:
        return t / attack
    if t > dur - release:
        return max(0.0, (dur - t) / release)
    return 1.0


def make_cute_blip():
    """Two-tone pastel rounded bubble chirp (880Hz -> 1175Hz)."""
    dur = 0.24
    out = []
    phase = 0.0
    for i in range(int(SR * dur)):
        t = i / SR
        if t < 0.09:
            freq = 820 + (980 - 820) * (t / 0.09)
        else:
            freq = 1175 + 40 * math.sin(2 * math.pi * 12 * (t - 0.09))
        phase += 2 * math.pi * freq / SR
        # Rounded sine + gentle 2nd harmonic
        sig = 0.85 * math.sin(phase) + 0.15 * math.sin(2 * phase)
        amp = env_ad(t, dur, 0.01, 0.09) * (0.85 if t < 0.09 else 1.0)
        out.append(sig * amp * 0.6)
    write_wav("censor_cute_blip.wav", out)


def make_val_ping():
    """Crisp Valorant-style metallic harmonic UI ping."""
    dur = 0.28
    out = []
    for i in range(int(SR * dur)):
        t = i / SR
        decay = math.exp(-t * 14.0)
        sig = (
            0.55 * math.sin(2 * math.pi * 1046.5 * t)
            + 0.30 * math.sin(2 * math.pi * 2093.0 * t) * math.exp(-t * 18.0)
            + 0.15 * math.sin(2 * math.pi * 3136.0 * t) * math.exp(-t * 28.0)
        )
        amp = min(1.0, t / 0.004) * decay
        out.append(sig * amp * 0.65)
    write_wav("censor_val_ping.wav", out)


def make_duck_pop():
    """Comedic soft duck quack / cartoon pop."""
    dur = 0.26
    out = []
    phase = 0.0
    for i in range(int(SR * dur)):
        t = i / SR
        # Pitch bend down -> up -> nasal quack drop
        if t < 0.06:
            f = 420 + 260 * (t / 0.06)
        else:
            f = 680 - 300 * ((t - 0.06) / 0.20)
        phase += 2 * math.pi * f / SR
        # Nasal odd harmonics with soft clamp
        raw = (
            0.50 * math.sin(phase)
            + 0.32 * math.sin(2 * phase)
            + 0.22 * math.sin(3 * phase)
            + 0.12 * math.sin(5 * phase)
        )
        sig = math.tanh(raw * 1.4)
        amp = env_ad(t, dur, 0.006, 0.06) * (0.9 + 0.1 * math.sin(2 * math.pi * 35 * t))
        out.append(sig * amp * 0.55)
    write_wav("censor_duck_pop.wav", out)


def make_tv_soft():
    """Classic 1 kHz TV censor beep softened (~-12 dB) with smooth edges."""
    dur = 0.32
    out = []
    for i in range(int(SR * dur)):
        t = i / SR
        sig = math.sin(2 * math.pi * 1000.0 * t)
        amp = env_ad(t, dur, 0.012, 0.025)
        out.append(sig * amp * 0.25)  # intentionally softer than others
    # Save directly without normalizing up so it really sits gently at ~-12 dBFS
    path = OUT_DIR / "censor_tv_soft.wav"
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(struct.pack(f"<{len(out)}h", *(int(s * 32767) for s in out)))
    print(f"[OK] {path.name:26s} | {len(out)/SR*1000:5.0f} ms | {path.stat().st_size//1024:2d} KB")


def make_soft_mute_demo():
    """Tiny muted-click / air cutout demo (no beep, gentle 20ms tape-dip feel)."""
    dur = 0.32
    out = []
    for i in range(int(SR * dur)):
        t = i / SR
        if t < 0.03:
            # tiny muted low thump indicating vocal duck onset
            sig = math.sin(2 * math.pi * 180 * t) * math.exp(-t * 95) * 0.22
        elif t > dur - 0.03:
            lt = t - (dur - 0.03)
            sig = math.sin(2 * math.pi * 150 * lt) * math.exp(-lt * 105) * 0.16
        else:
            sig = 0.0
        out.append(sig)
    path = OUT_DIR / "censor_soft_mute_demo.wav"
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(struct.pack(f"<{len(out)}h", *(int(s * 32767) for s in out)))
    print(f"[OK] {path.name:28s} | {len(out)/SR*1000:5.0f} ms | {path.stat().st_size//1024:2d} KB")


def _write_raw(name: str, samples: list[float]):
    path = OUT_DIR / name
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(struct.pack(f"<{len(samples)}h", *(max(-32767, min(32767, int(s * 32767))) for s in samples)))
    print(f"[OK] {path.name:28s} | {len(samples)/SR*1000:5.0f} ms | {path.stat().st_size//1024:2d} KB")


def make_mute_variations():
    """6 tasteful soft-mute / cutout variations (no harsh beeps)."""
    import random

    dur = 0.34
    n = int(SR * dur)

    # 1. Analog tape dip (warm downward pitch drop into silence -> subtle upward release)
    s = []
    ph1 = ph2 = 0.0
    for i in range(n):
        t = i / SR
        if t < 0.045:
            f = 260 - 155 * (t / 0.045)
            ph1 += 2 * math.pi * f / SR
            s.append(math.sin(ph1) * math.exp(-t * 48) * 0.24)
        elif t > dur - 0.045:
            lt = t - (dur - 0.045)
            f = 115 + 110 * (lt / 0.045)
            ph2 += 2 * math.pi * f / SR
            s.append(math.sin(ph2) * (lt / 0.045) * math.exp(-(0.045 - lt) * 35) * 0.16)
        else:
            s.append(0.0)
    _write_raw("mute_01_tape_dip.wav", s)

    # 2. Whisper air puff (low-passed soft breath on/off)
    rng = random.Random(7)
    lp = 0.0
    s = []
    for i in range(n):
        t = i / SR
        noise = rng.random() * 2 - 1
        lp = lp + 0.09 * (noise - lp)
        if t < 0.055:
            env = math.sin(math.pi * t / 0.055)
            s.append(lp * env * 0.42)
        elif t > dur - 0.04:
            lt = t - (dur - 0.04)
            env = math.sin(math.pi * lt / 0.04)
            s.append(lp * env * 0.24)
        else:
            s.append(0.0)
    _write_raw("mute_02_air_puff.wav", s)

    # 3. Studio mic switch (subtle Discord/PTT-style double soft click)
    s = []
    for i in range(n):
        t = i / SR
        if t < 0.024:
            v = (0.6 * math.sin(2 * math.pi * 520 * t) + 0.4 * math.sin(2 * math.pi * 1040 * t)) * math.exp(-t * 155) * 0.20
            s.append(v)
        elif t > dur - 0.024:
            lt = t - (dur - 0.024)
            v = (0.6 * math.sin(2 * math.pi * 380 * lt) + 0.4 * math.sin(2 * math.pi * 760 * lt)) * math.exp(-lt * 165) * 0.15
            s.append(v)
        else:
            s.append(0.0)
    _write_raw("mute_03_mic_switch.wav", s)

    # 4. Velvet wooden tick (damped soft organic marimba-like tap marking mute)
    s = []
    for i in range(n):
        t = i / SR
        if t < 0.032:
            v = (0.75 * math.sin(2 * math.pi * 680 * t) + 0.25 * math.sin(2 * math.pi * 1390 * t)) * math.exp(-t * 130) * 0.18
            s.append(v)
        elif t > dur - 0.028:
            lt = t - (dur - 0.028)
            v = math.sin(2 * math.pi * 490 * lt) * math.exp(-lt * 140) * 0.12
            s.append(v)
        else:
            s.append(0.0)
    _write_raw("mute_04_velvet_tick.wav", s)

    # 5. Deep sub thump (rounder/deeper version of soft_mute_demo)
    s = []
    for i in range(n):
        t = i / SR
        if t < 0.045:
            v = math.sin(2 * math.pi * (130 - 35 * (t / 0.045)) * t) * math.exp(-t * 62) * 0.28
            s.append(v)
        elif t > dur - 0.04:
            lt = t - (dur - 0.04)
            v = math.sin(2 * math.pi * (105 - 20 * (lt / 0.04)) * lt) * math.exp(-lt * 70) * 0.18
            s.append(v)
        else:
            s.append(0.0)
    _write_raw("mute_05_sub_thump.wav", s)

    # 6. Reverse shh sweep into silent cut
    rng2 = random.Random(21)
    lp2 = 0.0
    s = []
    for i in range(n):
        t = i / SR
        noise = rng2.random() * 2 - 1
        lp2 = lp2 + (0.04 + 0.14 * min(1.0, t / 0.07)) * (noise - lp2)
        if t < 0.07:
            env = (t / 0.07) ** 1.8
            s.append(lp2 * env * 0.34)
        elif t > dur - 0.03:
            lt = t - (dur - 0.03)
            s.append(math.sin(2 * math.pi * 160 * lt) * math.exp(-lt * 110) * 0.14)
        else:
            s.append(0.0)
    _write_raw("mute_06_reverse_shh.wav", s)


if __name__ == "__main__":
    make_cute_blip()
    make_val_ping()
    make_duck_pop()
    make_tv_soft()
    make_soft_mute_demo()
    make_mute_variations()
    print("DONE_CENSOR_SFX")
