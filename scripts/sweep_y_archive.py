import json
import re
import subprocess
import time
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
import numpy as np

DIRS = [
    Path(r"Y:\Videos\Valorant"),
    Path(r"Y:\Videos\NVIDIA\Valorant"),
]
OUT_DIR = Path(r"Y:\valorant-work\scan")
WAV_DIR = OUT_DIR / "wav"
OUT_DIR.mkdir(parents=True, exist_ok=True)
WAV_DIR.mkdir(parents=True, exist_ok=True)

DATE_RE = re.compile(r"Valorant\s+(\d{4})\.(\d{2})\.(\d{2})")


def extract_date(clip: Path) -> str:
    m = DATE_RE.search(clip.name)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    return datetime.fromtimestamp(clip.stat().st_mtime).strftime("%Y-%m-%d")


def probe_clip(clip: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(clip)],
        capture_output=True,
        text=True,
    )
    dur = 300.0
    w, h, color_transfer = 0, 0, "sdr"
    if r.stdout:
        d = json.loads(r.stdout)
        dur = float(d.get("format", {}).get("duration", 300.0))
        vs = [s for s in d.get("streams", []) if s.get("codec_type") == "video"]
        if vs:
            w = int(vs[0].get("width", 0))
            h = int(vs[0].get("height", 0))
            color_transfer = vs[0].get("color_transfer", "sdr")

    wav = WAV_DIR / f"{clip.stem}.wav"
    if not wav.exists():
        subprocess.run(
            ["ffmpeg", "-y", "-vn", "-i", str(clip), "-ac", "1", "-ar", "16000", str(wav)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )

    with wave.open(str(wav), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    n_secs = max(1, len(audio) // sr)
    rms = [float(np.sqrt(np.mean(audio[i * sr : (i + 1) * sr] ** 2))) for i in range(n_secs)]
    top_audio = sorted([(i, round(v, 3)) for i, v in enumerate(rms)], key=lambda x: x[1], reverse=True)[:5]

    probe_times = set(range(max(4, int(dur) - 65), max(5, int(dur) - 2), 3))
    for sec, _ in top_audio[:4]:
        for dt in (-4, 0, 4):
            t = max(2, min(max(3, int(dur) - 2), sec + dt))
            probe_times.add(t)

    teal_hits = []
    banner_hits = []
    for t in sorted(probe_times):
        p = subprocess.run(
            ["ffmpeg", "-y", "-ss", str(t), "-i", str(clip), "-frames:v", "1", "-vf", "scale=960:540", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
            capture_output=True,
        )
        if p.returncode != 0 or len(p.stdout) < 960 * 540 * 3:
            continue
        img = np.frombuffer(p.stdout[: 960 * 540 * 3], dtype=np.uint8).reshape((540, 960, 3)).astype(np.float32)

        kf = img[25:150, 720:955]
        teal_pct = float(np.mean((kf[:, :, 1] > kf[:, :, 0] + 22) & (kf[:, :, 1] > 95) & (kf[:, :, 2] > 70)) * 100)

        bn = img[85:140, 380:580]
        gold_pct = float(np.mean((bn[:, :, 0] > 130) & (bn[:, :, 1] > 110) & (bn[:, :, 2] < 100)) * 100)

        if 1.4 <= teal_pct <= 38.0:
            teal_hits.append((t, round(teal_pct, 2)))
        if 4.0 <= gold_pct <= 55.0:
            banner_hits.append((t, round(gold_pct, 2)))

    return {
        "name": clip.name,
        "clip": str(clip),
        "date": extract_date(clip),
        "dur": round(dur, 1),
        "res": f"{w}x{h}",
        "color_transfer": color_transfer,
        "top_audio": top_audio,
        "teal_hits": teal_hits,
        "banner_hits": banner_hits,
        "score": round(len(teal_hits) * 3.0 + len(banner_hits) * 2.5 + (top_audio[0][1] * 10 if top_audio else 0), 2),
    }


def main():
    t0 = time.time()
    clips = []
    for d in DIRS:
        if d.exists():
            clips.extend(sorted(d.glob("*.mp4")))
    print(f"Sweeping {len(clips)} Y: Valorant ShadowPlay clips (2023-2025)...", flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(probe_clip, c): c.name for c in clips}
        for fut in as_completed(futs):
            try:
                res = fut.result()
                results.append(res)
                print(
                    f"  [{res['date']}] {res['name']} ({res['dur']}s) | score={res['score']} | kf={len(res['teal_hits'])} | bn={len(res['banner_hits'])}",
                    flush=True,
                )
            except Exception as e:
                print(f"  [ERR] {futs[fut]}: {e}", flush=True)

    results.sort(key=lambda r: r["score"], reverse=True)
    out_p = OUT_DIR / "y_archive_sweep.json"
    out_p.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"DONE_Y_SWEEP ({len(results)} clips) in {time.time()-t0:.1f}s -> {out_p}", flush=True)


if __name__ == "__main__":
    main()
