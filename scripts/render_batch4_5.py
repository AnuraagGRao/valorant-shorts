import shutil
import subprocess
import time
from pathlib import Path

PROJ = Path(r"z:\Coding\Weekend Stuff\valorant-shorts")
BUNDLE_DIR = Path(r"Y:\valorant-work\bundle_b45")
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\output\shorts")
OUT_DIR.mkdir(parents=True, exist_ok=True)
VERIFY_DIR = Path(r"Y:\valorant-work\scan\render_verify")
VERIFY_DIR.mkdir(parents=True, exist_ok=True)

JOBS = [
    # Remaining Batch 4 (2026 C: ShadowPlay)
    ("Beat26May08AceShort", "beat_26_may08_ace_9x16.mp4", [2.2, 18.8, 24.8]),
    ("Beat26May08ClutchShort", "beat_26_may08_clutch_9x16.mp4", [2.0, 9.8, 16.0]),
    ("Beat26Aug22ClutchShort", "beat_26_aug22_clutch_9x16.mp4", [2.5, 11.2, 17.0]),
    ("Beat26Apr28PistolShort", "beat_26_apr28_pistol_9x16.mp4", [2.2, 11.5, 16.8]),
    ("Beat26VaultAces16x9", "beat_26_vault_aces_16x9.mp4", [18.0, 48.0, 78.0, 106.0, 130.0]),
    # Batch 5 (2023 Y: ShadowPlay Throwbacks)
    ("Beat23Oct20AceShort", "beat_23_oct20_ace_9x16.mp4", [3.6, 11.0, 15.2]),
    ("Beat23Oct21AceShort", "beat_23_oct21_ace_9x16.mp4", [2.0, 13.5, 23.5]),
    ("Beat23Oct23AceShort", "beat_23_oct23_ace_9x16.mp4", [2.5, 21.2, 31.5]),
    ("Beat23Nov13AceShort", "beat_23_nov13_ace_9x16.mp4", [2.8, 14.5, 22.8]),
    ("Beat23Dec20AceShort", "beat_23_dec20_ace_9x16.mp4", [3.0, 14.0, 23.5]),
    ("Beat23Oct09TwoHpShort", "beat_23_oct09_2hp_9x16.mp4", [2.0, 20.0, 27.5]),
    ("Beat23ThrowbackAces16x9", "beat_23_throwback_aces_16x9.mp4", [15.0, 40.0, 72.0, 96.0, 122.0, 150.0]),
]


def main():
    t_all = time.time()
    if BUNDLE_DIR.exists():
        shutil.rmtree(BUNDLE_DIR, ignore_errors=True)

    print("[BUNDLE_START] Creating Batch 4+5 Remotion bundle on Y:...", flush=True)
    b_res = subprocess.run(
        ["npx.cmd", "remotion", "bundle", "src/index.ts", "--out-dir", str(BUNDLE_DIR)],
        cwd=str(PROJ),
        capture_output=True,
        text=True,
    )
    if b_res.returncode != 0:
        print(f"[BUNDLE_ERR] {b_res.stderr[-600:]}", flush=True)
        return
    print(f"[BUNDLE_OK] Ready in {time.time()-t_all:.1f}s", flush=True)

    for comp_id, out_name, probe_secs in JOBS:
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
            print(f"[RENDER_ERR] {comp_id}: {res.stderr[-600:]}", flush=True)
            continue
        mb = out_p.stat().st_size / (1024 * 1024)
        print(f"[RENDER_OK] {out_name} | {mb:.1f} MB | {time.time()-t0:.1f}s", flush=True)
        for i, sec in enumerate(probe_secs):
            img_p = VERIFY_DIR / f"{comp_id}_{i}.jpg"
            subprocess.run(
                ["ffmpeg", "-y", "-ss", str(sec), "-i", str(out_p), "-frames:v", "1", "-vf", "scale=540:-1", "-q:v", "3", str(img_p)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

    shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
    print(f"DONE_BATCH4_5_RENDER in {time.time()-t_all:.1f}s", flush=True)


if __name__ == "__main__":
    main()
