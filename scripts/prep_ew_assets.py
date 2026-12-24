import json
import subprocess
import wave
from pathlib import Path
import numpy as np

PUBLIC = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\public")
EW_CLIPS = PUBLIC / "ew_clips"
EW_SFX = PUBLIC / "ew_sfx"
EW_CLIPS.mkdir(parents=True, exist_ok=True)
EW_SFX.mkdir(parents=True, exist_ok=True)

SR = 44100


def write_wav(path: Path, samples: np.ndarray) -> None:
    samples = np.clip(samples, -1.0, 1.0)
    pcm = (samples * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def forge_meme_sfx() -> None:
    # 1. Vine Boom: punchy sub-bass drop (110Hz -> 34Hz) + gritty transient
    t = np.linspace(0, 1.1, int(SR * 1.1), endpoint=False)
    freq = 110.0 * np.exp(-t * 4.5) + 34.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 3.4) * (1.0 - np.exp(-t * 180.0))
    boom = np.tanh(np.sin(phase) * 2.2) * env * 0.92
    write_wav(EW_SFX / "vine_boom.wav", boom)

    # 2. Pop-in caption blip
    t = np.linspace(0, 0.09, int(SR * 0.09), endpoint=False)
    f = 420.0 + 520.0 * (t / 0.09)
    pop = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38.0) * 0.55
    write_wav(EW_SFX / "pop_in.wav", pop)

    # 3. Cartoon Bonk
    t = np.linspace(0, 0.25, int(SR * 0.25), endpoint=False)
    f = 280.0 + 180.0 * np.exp(-t * 25.0)
    bonk = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14.0) * 0.75
    write_wav(EW_SFX / "bonk.wav", bonk)

    # 4. Whoosh transition
    t = np.linspace(0, 0.28, int(SR * 0.28), endpoint=False)
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 1, len(t))
    # simple moving average envelope + bandpass feel
    env = np.sin(np.pi * t / 0.28) ** 1.6
    whoosh = np.convolve(noise, np.ones(18) / 18.0, mode="same") * env * 0.8
    write_wav(EW_SFX / "whoosh.wav", whoosh)

    # 5. Error chord (comedy whiff)
    t = np.linspace(0, 0.45, int(SR * 0.45), endpoint=False)
    chord = (np.sin(2 * np.pi * 311.13 * t) + 0.8 * np.sin(2 * np.pi * 466.16 * t)) * 0.4
    env = np.exp(-t * 5.0)
    write_wav(EW_SFX / "error_chord.wav", np.tanh(chord * 1.4) * env * 0.65)
    print("[OK] Forged 5 Eggwick meme SFX WAVs in public/ew_sfx/")


SEGMENTS = [
    ("lotus_clutch.mp4", r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.12.15 - 22.29.17.04.DVR.mp4", 238, 38),
    ("bind_ace.mp4", r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.12.08 - 23.26.33.02.DVR.mp4", 242, 54),
    ("haven_ace.mp4", r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.12.08 - 01.16.59.02.DVR.mp4", 262, 34),
]


def trim_tonemap_clips() -> None:
    vf = (
        "fps=60,"
        "zscale=t=linear:npl=100,format=gbrpf32le,"
        "zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
        "zscale=t=bt709:m=bt709:r=tv,"
        "eq=contrast=1.08:saturation=1.18,"
        "format=yuv420p"
    )
    for out_name, src, ss, dur in SEGMENTS:
        out_p = EW_CLIPS / out_name
        print(f"[*] Trimming & HDR->SDR tonemapping {out_name} ({ss}s +{dur}s)...", flush=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-ss", str(ss), "-t", str(dur), "-i", src,
                "-vf", vf,
                "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                str(out_p),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        print(f"[OK] Saved {out_p} ({out_p.stat().st_size // (1024*1024)} MB)", flush=True)


if __name__ == "__main__":
    forge_meme_sfx()
    trim_tonemap_clips()
