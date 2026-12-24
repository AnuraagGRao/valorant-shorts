import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import numpy as np

SCAN_REPORT = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_nov_dec\scan_report.json")
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_nov_dec")

def probe_frame_kill_score(clip_str: str, sec: float) -> tuple[float, float, float]:
    """
    Seek to `sec` and grab 1 raw RGB frame (1920x1080) quickly.
    Wait: raw 1920x1080 is 6MB. Even faster: crop bottom-center kill skull (240x160 at 840,820)
    AND top-center round banner (480x140 at 720,170) in a single filter?
    Actually grabbing full frame scaled to 960x540 takes 0.15s and 1.5MB, letting us check both HUD regions!
    """
    cmd = [
        "ffmpeg", "-y", "-ss", f"{sec:.1f}", "-i", clip_str,
        "-frames:v", "1", "-vf", "scale=960:540",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"
    ]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0 or len(p.stdout) < 960 * 540 * 3:
        return (0.0, 0.0, 0.0)
    img = np.frombuffer(p.stdout[: 960 * 540 * 3], dtype=np.uint8).reshape((540, 960, 3)).astype(np.float32)

    # Note: source is HDR10 pq (smpte2084), so raw un-tonemapped RGB appears flatter/darker-midtones,
    # while bright HUD colors still have high R-G / G-R / saturation ratios!
    # 1. Kill banner skull area at 960x540: y=410..495, x=430..530
    kb = img[410:495, 430:530]
    r, g, b = kb[:, :, 0], kb[:, :, 1], kb[:, :, 2]
    red_hits = np.mean((r > g + 35) & (r > b + 35) & (r > 90))
    gold_hits = np.mean((r > 130) & (g > 105) & (b < 80) & ((r - b) > 60))

    # 2. Top-right killfeed green/cyan player highlight border: y=30..150, x=730..955
    kf = img[30:150, 730:955]
    kr, kg, kb_c = kf[:, :, 0], kf[:, :, 1], kf[:, :, 2]
    teal_hits = np.mean((kg > kr + 25) & (kg > 100) & (kb_c > 75))

    return (round(float(red_hits * 100), 2), round(float(gold_hits * 100), 2), round(float(teal_hits * 100), 2))

def scan_clip(entry: dict) -> dict:
    clip_str = entry["clip"]
    name = entry["name"]
    dur = float(entry["duration_sec"])
    # Sample timestamps:
    # - All cluster windows [peak-18 .. peak+10] at 2s step
    # - Plus late-clip climax [225 .. min(dur-1, 298)] at 2s step
    times = set()
    for c in entry["clusters"]:
        for t in range(max(2, c["peak_sec"] - 18), min(int(dur) - 1, c["peak_sec"] + 12), 2):
            times.add(float(t))
    for t in range(225, min(int(dur) - 1, 298), 2):
        times.add(float(t))
    # Also coarse 10s sweep across whole clip so no quiet multi-kill is missed
    for t in range(5, int(dur) - 2, 10):
        times.add(float(t))

    sorted_times = sorted(times)
    hits = []
    for t in sorted_times:
        red_p, gold_p, teal_p = probe_frame_kill_score(clip_str, t)
        score = red_p * 1.5 + gold_p * 1.5 + teal_p * 1.0
        if red_p >= 1.2 or gold_p >= 1.2 or teal_p >= 1.5:
            hits.append({"t": t, "red": red_p, "gold": gold_p, "teal": teal_p, "score": round(score, 2)})

    return {"name": name, "clip": clip_str, "probes": len(sorted_times), "hits": hits}

def main():
    t0 = time.time()
    report = json.loads(SCAN_REPORT.read_text(encoding="utf-8"))
    # Scan all 14 entries (including Dec unused windows!)
    results = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(scan_clip, e): e["name"] for e in report}
        for fut in as_completed(futs):
            res = fut.result()
            results.append(res)
            top = sorted(res["hits"], key=lambda h: h["score"], reverse=True)[:6]
            print(f"[DONE] {res['name']} ({res['probes']} probes) | hits={len(res['hits'])} | top={[(h['t'], h['score']) for h in top]}", flush=True)

    results.sort(key=lambda r: r["name"], reverse=True)
    out_path = OUT_DIR / "optical_kill_hits.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"OPTICAL_DONE in {time.time()-t0:.1f}s -> {out_path}", flush=True)

if __name__ == "__main__":
    main()
