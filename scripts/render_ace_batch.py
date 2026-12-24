import shutil
import subprocess
import time
from pathlib import Path

PROJ = Path(r"z:\Coding\Weekend Stuff\valorant-shorts")
BUNDLE_DIR = PROJ / "build_ace_bundle"
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\output\shorts")
OUT_DIR.mkdir(parents=True, exist_ok=True)
VERIFY_DIR = PROJ / "scripts" / "scan_archive" / "render_verify"
VERIFY_DIR.mkdir(parents=True, exist_ok=True)

JOBS = [
    ("BeatSplitSheriffAceShort", "beat_split_sheriff_ace_9x16.mp4", [2.2, 10.0, 17.5, 22.8]),
    ("BeatCorrodeDragonAceShort", "beat_corrode_dragon_ace_9x16.mp4", [2.2, 6.5, 10.8, 13.5]),
    ("BeatSplitPhantomAceShort", "beat_split_phantom_ace_9x16.mp4", [2.2, 6.5, 14.5, 21.2]),
    ("BeatAscentNeonAceShort", "beat_ascent_neon_ace_9x16.mp4", [2.2, 6.0, 12.2, 18.5]),
    ("BeatSixAces16x9", "beat_six_aces_each_kill_16x9.mp4", [22.0, 38.0, 62.5, 85.0, 105.0, 126.0]),
]


def main():
    t_all = time.time()
    if BUNDLE_DIR.exists():
        shutil.rmtree(BUNDLE_DIR, ignore_errors=True)

    print("[BUNDLE_START] Creating shared Remotion bundle...", flush=True)
    b_res = subprocess.run(
        ["npx.cmd", "remotion", "bundle", "src/index.ts", "--out-dir", str(BUNDLE_DIR)],
        cwd=str(PROJ),
        capture_output=True,
        text=True,
    )
    if b_res.returncode != 0:
        print(f"[BUNDLE_ERR] {b_res.stderr[-600:]}", flush=True)
        print(b_res.stdout[-400:], flush=True)
        return
    print(f"[BUNDLE_OK] Ready in {time.time()-t_all:.1f}s", flush=True)

    for comp_id, out_name, probe_secs in JOBS:
        out_p = OUT_DIR / out_name
        t0 = time.time()
        print(f"[RENDER_START] {comp_id} -> {out_p}", flush=True)
        cmd = [
            "npx.cmd", "remotion", "render", str(BUNDLE_DIR), comp_id, str(out_p),
            "--overwrite",
        ]
        res = subprocess.run(cmd, cwd=str(PROJ), capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[RENDER_ERR] {comp_id}: {res.stderr[-600:]}", flush=True)
            print(res.stdout[-400:], flush=True)
            continue
        mb = out_p.stat().st_size / (1024 * 1024)
        print(f"[RENDER_OK] {out_name} | {mb:.1f} MB | {time.time()-t0:.1f}s", flush=True)

        # Pack 1 contact-sheet strip of verification stills per video
        for i, sec in enumerate(probe_secs):
            img_p = VERIFY_DIR / f"{comp_id}_{i}.jpg"
            subprocess.run(
                ["ffmpeg", "-y", "-ss", str(sec), "-i", str(out_p), "-frames:v", "1", "-vf", "scale=540:-1", "-q:v", "3", str(img_p)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )

    shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
    print(f"DONE_RENDER_BATCH in {time.time()-t_all:.1f}s", flush=True)


if __name__ == "__main__":
    main()
