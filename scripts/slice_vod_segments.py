r"""
Targeted VOD Highlight Slicer for K-Crew (Kei OS // RadiCalzMad)
Pulls ONLY selected timestamp windows from a YouTube stream via yt-dlp --download-sections
(zero multi-GB full-VOD download) into Y:\valorant-work\vod_pilot\<vid>_slices\.
"""

import argparse
import json
import subprocess
from pathlib import Path

PROJ = Path(r"z:\Coding\Weekend Stuff\valorant-shorts")
YT_DLP = PROJ / ".venv" / "Scripts" / "yt-dlp.exe"
OUT_ROOT = Path(r"Y:\valorant-work\vod_pilot")


def slice_one(vid: str, tag: str, start: str, end: str, out_dir: Path) -> Path | None:
    out_mp4 = out_dir / f"{tag}.mp4"
    if out_mp4.exists() and out_mp4.stat().st_size > 100_000:
        print(f"  [SKIP_EXISTS] {out_mp4.name} ({out_mp4.stat().st_size/1048576:.1f} MB)", flush=True)
        return out_mp4
    cmd = [
        str(YT_DLP), "--no-warnings",
        "-f", "299+140/298+140/bv*[height<=1080][dynamic_range=SDR][ext=mp4]+ba[ext=m4a]/b[height<=1080]",
        "--download-sections", f"*{start}-{end}",
        "--force-keyframes-at-cuts",
        "-o", str(out_mp4),
        f"https://www.youtube.com/watch?v={vid}",
    ]
    import time
    for attempt in range(1, 3):
        print(f"  [PULL] {tag} ({start} -> {end}) [try {attempt}/2]", flush=True)
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and out_mp4.exists() and out_mp4.stat().st_size > 100_000:
            print(f"  [OK] {out_mp4.name} ({out_mp4.stat().st_size/1048576:.1f} MB)", flush=True)
            return out_mp4
        if attempt == 1:
            time.sleep(2.5)
    print(f"  [ERR] {tag}: {r.stderr[-400:]}", flush=True)
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("vid")
    p.add_argument("--plan", required=True, help="JSON list of {tag, start, end, label}")
    args = p.parse_args()

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    out_dir = OUT_ROOT / f"{args.vid}_slices"
    out_dir.mkdir(parents=True, exist_ok=True)
    ok = 0
    for item in plan:
        res = slice_one(args.vid, item["tag"], item["start"], item["end"], out_dir)
        if res:
            ok += 1
            # Grab 1 crisp mid-slice QA frame
            mid = OUT_ROOT / f"{args.vid}_slice_frames"
            mid.mkdir(parents=True, exist_ok=True)
            subprocess.run([
                "ffmpeg", "-y", "-v", "quiet", "-ss", "20", "-i", str(res),
                "-frames:v", "1", "-vf", "scale=960:-1", "-q:v", "3", str(mid / f"{item['tag']}.jpg"),
            ])
    print(f"\n[DONE_SLICE] {ok}/{len(plan)} slices ready in {out_dir}", flush=True)


if __name__ == "__main__":
    main()
