import shutil
import subprocess
import time
from pathlib import Path

PROJ = Path(r"z:\Coding\Weekend Stuff\valorant-shorts")
BUNDLE_DIR = PROJ / "build_batch3_bundle"
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\output\shorts")
OUT_DIR.mkdir(parents=True, exist_ok=True)
VERIFY_DIR = PROJ / "scripts" / "scan_archive" / "render_verify"
VERIFY_DIR.mkdir(parents=True, exist_ok=True)

JOBS = [
    ("BeatDec08NineSecondAceShort", "beat_dec08_9sec_ace_9x16.mp4", [2.8, 8.2, 11.8]),
    ("BeatDec18SunsetCloveAceShort", "beat_dec18_sunset_clove_ace_9x16.mp4", [2.4, 11.8, 17.2]),
    ("BeatDec15LotusCloveAceShort", "beat_dec15_lotus_clove_ace_9x16.mp4", [2.0, 14.8, 19.0]),
    ("BeatDec08PearlCloveAceShort", "beat_dec08_pearl_clove_ace_9x16.mp4", [2.2, 13.5, 18.2]),
    ("BeatCorrode22HpGhost4kShort", "beat_corrode_22hp_ghost_4k_9x16.mp4", [2.0, 9.5, 18.8]),
    ("BeatDecFourAces16x9", "beat_dec_four_aces_16x9.mp4", [11.5, 31.0, 52.0, 74.0, 95.0]),
]


def main():
    t_all = time.time()
    if BUNDLE_DIR.exists():
        shutil.rmtree(BUNDLE_DIR, ignore_errors=True)

    print("[BUNDLE_START] Creating Batch 3 Remotion bundle...", flush=True)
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
            ["npx.cmd", "remotion", "render", str(BUNDLE_DIR), comp_id, str(out_p), "--overwrite"],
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
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )

    shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
    print(f"DONE_BATCH3_RENDER in {time.time()-t_all:.1f}s", flush=True)


if __name__ == "__main__":
    main()
