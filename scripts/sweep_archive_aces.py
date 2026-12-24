import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import numpy as np

NV = Path(r"C:\Users\anura\Videos\NVIDIA\Valorant")
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_archive")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Already scanned 14 (Nov-Dec 2026)
ALL_NV = sorted(NV.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
ARCHIVE_CLIPS = ALL_NV[14:]  # 30 clips (Oct 2026 back to Apr 2026)

def probe_clip_tail(clip: Path) -> dict:
    # 1. Get duration
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", str(clip)],
        capture_output=True, text=True
    )
    dur = float(json.loads(r.stdout)["format"]["duration"]) if r.stdout else 300.0

    # 2. Extract 16kHz mono WAV to check audio RMS spikes (0.25s/clip)
    wav = OUT_DIR / f"{clip.stem}.wav"
    if not wav.exists():
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(clip), "-vn", "-ac", "1", "-ar", "16000", str(wav)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
        )
    import wave
    with wave.open(str(wav), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    n_secs = len(audio) // sr
    rms = [float(np.sqrt(np.mean(audio[i*sr:(i+1)*sr]**2))) for i in range(n_secs)]
    top_audio = sorted([(i, round(v, 3)) for i, v in enumerate(rms)], key=lambda x: x[1], reverse=True)[:5]

    # 3. Optical probe on tail [max(5, dur-65) .. dur-2] every 3s + top audio peaks
    probe_times = set(range(max(4, int(dur) - 65), max(5, int(dur) - 2), 3))
    for sec, _ in top_audio[:3]:
        for dt in (-4, 0, 4):
            t = max(2, min(int(dur) - 2, sec + dt))
            probe_times.add(t)

    teal_hits = []
    banner_hits = []
    for t in sorted(probe_times):
        p = subprocess.run(
            ["ffmpeg", "-y", "-ss", str(t), "-i", str(clip), "-frames:v", "1", "-vf", "scale=960:540", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
            capture_output=True
        )
        if p.returncode != 0 or len(p.stdout) < 960 * 540 * 3:
            continue
        img = np.frombuffer(p.stdout[: 960 * 540 * 3], dtype=np.uint8).reshape((540, 960, 3)).astype(np.float32)

        # Top-right killfeed green/teal border (y=25..150, x=720..955)
        kf = img[25:150, 720:955]
        teal_pct = float(np.mean((kf[:, :, 1] > kf[:, :, 0] + 22) & (kf[:, :, 1] > 95) & (kf[:, :, 2] > 70)) * 100)

        # Round-end ACE / WON gold-teal banner (y=85..140, x=380..580)
        bn = img[85:140, 380:580]
        gold_pct = float(np.mean((bn[:, :, 0] > 130) & (bn[:, :, 1] > 110) & (bn[:, :, 2] < 100)) * 100)

        if teal_pct >= 1.4:
            teal_hits.append((t, round(teal_pct, 2)))
        if gold_pct >= 4.0:
            banner_hits.append((t, round(gold_pct, 2)))

    return {
        "name": clip.name,
        "clip": str(clip),
        "dur": round(dur, 1),
        "top_audio": top_audio,
        "teal_hits": teal_hits,
        "banner_hits": banner_hits,
        "score": round(len(teal_hits) * 3.0 + len(banner_hits) * 2.5 + (top_audio[0][1] * 10 if top_audio else 0), 2),
    }

def main():
    t0 = time.time()
    print(f"Sweeping {len(ARCHIVE_CLIPS)} Apr-Oct 2026 NVIDIA Valorant clips...", flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(probe_clip_tail, c): c.name for c in ARCHIVE_CLIPS}
        for fut in as_completed(futs):
            res = fut.result()
            results.append(res)
            print(f"  {res['name']} ({res['dur']}s) | score={res['score']} | kf={len(res['teal_hits'])} | bn={len(res['banner_hits'])} | peaks={[x[0] for x in res['top_audio'][:3]]}", flush=True)

    results.sort(key=lambda r: r["score"], reverse=True)
    out_p = OUT_DIR / "archive_sweep.json"
    out_p.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"DONE_ARCHIVE_SWEEP in {time.time()-t0:.1f}s -> {out_p}", flush=True)

if __name__ == "__main__":
    main()
