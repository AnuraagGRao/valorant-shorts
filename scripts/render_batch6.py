import argparse
import shutil
import subprocess
import time
from pathlib import Path

PROJ = Path(r"z:\Coding\Weekend Stuff\valorant-shorts")
BUNDLE_DIR = Path(r"Y:\valorant-work\bundle_b6")
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\output\shorts")
OUT_DIR.mkdir(parents=True, exist_ok=True)
VERIFY_DIR = Path(r"Y:\valorant-work\scan\b6_render_verify")
VERIFY_DIR.mkdir(parents=True, exist_ok=True)

ALL_JOBS = [
    ("Beat25Jun08AceShort",       "beat_25_jun08_ace_9x16.mp4",       [3.4, 12.1, 15.8]),
    ("Beat24Sep18AceShort",       "beat_24_sep18_ace_9x16.mp4",       [3.3, 18.0, 20.5]),
    ("Beat26Apr28ClutchWinShort", "beat_26_apr28_clutch_win_9x16.mp4",[2.0, 14.0, 27.8]),
    ("Beat26Nov03DefuseShort",    "beat_26_nov03_defuse_9x16.mp4",    [2.8, 11.6, 22.0]),
    ("Beat23Oct15FlawlessShort",  "beat_23_oct15_flawless_9x16.mp4",  [2.2, 8.5, 15.0]),
    ("Beat23Sep18Yoru3kShort",    "beat_23_sep18_yoru3k_9x16.mp4",    [2.6, 5.6, 16.8]),
    ("BeatCrossEraVault16x9",     "beat_cross_era_vault_16x9.mp4",    [16.0, 40.0, 75.0, 100.0, 122.0]),
]


def ensure_bundle(rebuild: bool = False):
    if rebuild and BUNDLE_DIR.exists():
        shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
    if BUNDLE_DIR.exists() and (BUNDLE_DIR / "index.html").exists():
        print(f"[BUNDLE_REUSE] Reusing {BUNDLE_DIR}", flush=True)
        return True
    t0 = time.time()
    print(f"[BUNDLE_START] Creating Batch 6 Remotion bundle on Y:...", flush=True)
    b_res = subprocess.run(
        ["npx.cmd", "remotion", "bundle", "src/index.ts", "--out-dir", str(BUNDLE_DIR)],
        cwd=str(PROJ),
        capture_output=True,
        text=True,
    )
    if b_res.returncode != 0:
        print(f"[BUNDLE_ERR] {b_res.stderr[-800:]}", flush=True)
        return False
    print(f"[BUNDLE_OK] Ready in {time.time()-t0:.1f}s", flush=True)
    return True


def run_job(comp_id, out_name, probe_secs):
    out_p = OUT_DIR / out_name
    t0 = time.time()
    print(f"[RENDER_START] {comp_id} -> {out_p}", flush=True)
    res = subprocess.run(
        [
            "npx.cmd", "remotion", "render", str(BUNDLE_DIR), comp_id, str(out_p),
            "--overwrite", "--concurrency=3", "--timeout=120000",
        ],
        cwd=str(PROJ),
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        print(f"[RENDER_ERR] {comp_id}: {res.stderr[-800:]}", flush=True)
        return False
    mb = out_p.stat().st_size / (1024 * 1024)
    print(f"[RENDER_OK] {out_name} | {mb:.1f} MB | {time.time()-t0:.1f}s", flush=True)
    for i, sec in enumerate(probe_secs):
        img_p = VERIFY_DIR / f"{comp_id}_{i}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", str(sec), "-i", str(out_p), "-frames:v", "1", "-vf", "scale=540:-1", "-q:v", "4", str(img_p)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--canary", action="store_true", help="Render only the first 2 shots (Short + verify)")
    parser.add_argument("--rest", action="store_true", help="Render remaining jobs after canary passes")
    parser.add_argument("--ids", nargs="*", help="Render specific composition IDs")
    parser.add_argument("--rebuild-bundle", action="store_true")
    parser.add_argument("--cleanup", action="store_true", help="Remove bundle after render finishes")
    args = parser.parse_args()

    t_all = time.time()
    if not ensure_bundle(rebuild=args.rebuild_bundle):
        return

    if args.ids:
        jobs = [j for j in ALL_JOBS if j[0] in set(args.ids)]
    elif args.canary:
        jobs = ALL_JOBS[:2]
    elif args.rest:
        jobs = ALL_JOBS[2:]
    else:
        jobs = ALL_JOBS

    ok = 0
    for j in jobs:
        if run_job(*j):
            ok += 1

    if args.cleanup and BUNDLE_DIR.exists():
        shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
    print(f"DONE_BATCH6 {ok}/{len(jobs)} in {time.time()-t_all:.1f}s", flush=True)


if __name__ == "__main__":
    main()
