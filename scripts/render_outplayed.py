import argparse
import json
import shutil
import subprocess
import time
from pathlib import Path

from video_encode import remotion_hw_args

PROJ = Path(r"z:\Coding\Weekend Stuff\valorant-shorts")
CLIPS_DIR = Path(r"Y:\valorant-work\clips")
BUNDLE_DIR = Path(r"Y:\valorant-work\bundle_op")
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\output\shorts")
OUT_DIR.mkdir(parents=True, exist_ok=True)
VERIFY_DIR = Path(r"Y:\valorant-work\scan\op_verify")
VERIFY_DIR.mkdir(parents=True, exist_ok=True)

MATCH_OVERRIDES = {
    "M01": {
        "hookTitle": "30 KILLS ON HAVEN — WIN OR LOSE?",
        "bgmFile": "music/Full_Throttle_Logic.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m01_chamber_haven_30k_16x9.mp4",
    },
    "M02": {
        "hookTitle": "26 KILLS ON LOTUS — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Queima.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m02_hush_lotus_26k_16x9.mp4",
    },
    "M03": {
        "hookTitle": "36 KILLS — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Spike.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m03_hush_abyss_36k_16x9.mp4",
    },
    "M07": {
        "hookTitle": "16 KILLS ON BIND — WIN OR LOSE?",
        "bgmFile": "music/The_Sudden_Trip_Downstairs.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m07_hush_bind_16k_16x9.mp4",
    },
    "M08": {
        "hookTitle": "64% HS & 22 KILLS ON SUMMIT — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Quente.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m08_hush_summit_22k_16x9.mp4",
    },
    "M09": {
        "hookTitle": "21 KILLS ON ABYSS — WIN OR LOSE?",
        "bgmFile": "music/Before_the_Match.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m09_hush_abyss_21k_16x9.mp4",
    },
    "M10": {
        "hookTitle": "25 KILLS, 10 DEATHS — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Spike.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m10_hush_corrode_25k_16x9.mp4",
    },
    "M11": {
        "hookTitle": "64% HS, 22 KILLS — WIN OR LOSE?",
        "bgmFile": "music/Before_the_Match.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m11_reyna_sunset_22k_16x9.mp4",
    },
    "M03_BIND39": {
        "hookTitle": "39 KILLS ON BIND — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Spike.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m03b_hush_bind_39k_16x9.mp4",
        "keiVibe": "hype_ace",
    },
    "M24_CORRODE33": {
        "hookTitle": "33 KILLS & 57 FRAGS — WIN OR LOSE?",
        "bgmFile": "music/Full_Throttle_Logic.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m24_hush_corrode_33k_16x9.mp4",
        "keiVibe": "tilt_chaos",
    },
    "M31_LOTUS42": {
        "hookTitle": "42 KILLS ON LOTUS — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Spike.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m31_hush_lotus_42k_16x9.mp4",
        "keiVibe": "tilt_chaos",
    },
    "M15_SUNSET34": {
        "hookTitle": "34 KILLS ON SUNSET — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Queima.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m15_hush_sunset_34k_16x9.mp4",
        "keiVibe": "hype_ace",
    },
    "M32_SUNSET21": {
        "hookTitle": "21/5 & 57% HS — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Quente.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m32_hush_sunset_21k_16x9.mp4",
        "keiVibe": "chill_zen",
    },
    "M41_HAVEN29": {
        "hookTitle": "29 KILLS ON HAVEN — WIN OR LOSE?",
        "bgmFile": "music/Full_Throttle_Logic.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m41_hush_haven_29k_16x9.mp4",
        "keiVibe": "tilt_chaos",
    },
    "M12_BIND28": {
        "hookTitle": "28 KILLS & 54% HS ON BIND — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Spike.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m12_hush_bind_28k_16x9.mp4",
        "keiVibe": "hype_ace",
    },
    "M08_CORRODE27": {
        "hookTitle": "59% HS & 27 KILLS ON CORRODE — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Quente.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m08b_hush_corrode_27k_16x9.mp4",
        "keiVibe": "chill_zen",
    },
    "M39_ABYSS24": {
        "hookTitle": "3 CLUTCHES & 58% HS — WIN OR LOSE?",
        "bgmFile": "music/Before_the_Match.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m39_omen_abyss_24k_16x9.mp4",
        "keiVibe": "throwback_vault",
    },
    "M09_SUNSET24": {
        "hookTitle": "6K ACE & 24 KILLS ON SUNSET — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Spike.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m09b_hush_sunset_24k_16x9.mp4",
        "keiVibe": "hype_ace",
    },
    "M11_CORRODE25": {
        "hookTitle": "25 KILLS & 2 CLUTCHES ON CORRODE — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Queima.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m11b_hush_corrode_25k_16x9.mp4",
        "keiVibe": "tilt_chaos",
    },
    "M14_BIND26": {
        "hookTitle": "26 KILLS ON BIND — WIN OR LOSE?",
        "bgmFile": "music/Full_Throttle_Logic.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m14_hush_bind_26k_16x9.mp4",
        "keiVibe": "chill_zen",
    },
    "M40_RAZE20": {
        "hookTitle": "65% HS RAZE ON ABYSS — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Quente.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m40_raze_abyss_20k_16x9.mp4",
        "keiVibe": "throwback_vault",
    },
    "M30_LOTUS38": {
        "hookTitle": "38 KILLS & 58% HS ON LOTUS — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Spike.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m30_hush_lotus_38k_16x9.mp4",
        "keiVibe": "hype_ace",
        "keiOutfitPack": "w2",
    },
    "M33_SUMMIT20": {
        "hookTitle": "20/19/15 CHAOS ON SUMMIT — WIN OR LOSE?",
        "bgmFile": "music/The_Sudden_Trip_Downstairs.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m33_hush_summit_20k_16x9.mp4",
        "keiVibe": "tilt_chaos",
        "keiOutfitPack": "w2",
    },
    "M36_SUNSET19": {
        "hookTitle": "19 KILLS ON SUNSET — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Queima.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m36_hush_sunset_19k_16x9.mp4",
        "keiVibe": "throwback_vault",
        "keiOutfitPack": "w2",
    },
    "M38_SUMMIT15": {
        "hookTitle": "CLUTCH WIN ON SUMMIT? — HUSH FULL MATCH",
        "bgmFile": "music/Asfalto_Quente.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m38_hush_summit_15k_16x9.mp4",
        "keiVibe": "chill_zen",
        "keiOutfitPack": "w2",
    },
    "M49_BIND26": {
        "hookTitle": "26/11 & CLUTCH ON BIND — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Spike.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m49_hush_bind_26k_16x9.mp4",
        "keiVibe": "hype_ace",
        "keiOutfitPack": "w3",
    },
    "M50_SUMMIT30": {
        "hookTitle": "30 KILLS & 50% HS ON SUMMIT — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Queima.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m50_hush_summit_30k_16x9.mp4",
        "keiVibe": "throwback_vault",
        "keiOutfitPack": "w3",
    },
    "M07_BIND27": {
        "hookTitle": "27 KILLS & 59% HS ON BIND — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Quente.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m07b_hush_bind_27k_16x9.mp4",
        "keiVibe": "chill_zen",
        "keiOutfitPack": "w3",
    },
    "M05_SUMMIT26": {
        "hookTitle": "26/12/14 ON SUMMIT — WIN OR LOSE?",
        "bgmFile": "music/Full_Throttle_Logic.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m05_hush_summit_26k_16x9.mp4",
        "keiVibe": "hype_ace",
        "keiOutfitPack": "w3",
    },
    "M13_LOTUS24": {
        "hookTitle": "24/20 CHAOS ON LOTUS — WIN OR LOSE?",
        "bgmFile": "music/The_Sudden_Trip_Downstairs.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m13_hush_lotus_24k_16x9.mp4",
        "keiVibe": "tilt_chaos",
        "keiOutfitPack": "w3",
    },
    "M60_REYNA42": {
        "hookTitle": "42 KILLS REYNA + 5K ACE — WIN OR LOSE?",
        "bgmFile": "music/Severed_Power_Lines.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m60_reyna_sunset_42k_16x9.mp4",
        "keiVibe": "hype_ace",
        "keiOutfitPack": "w3",
    },
    "M40_HAVEN35": {
        "hookTitle": "35 KILLS & 2 CLUTCHES ON HAVEN — WIN OR LOSE?",
        "bgmFile": "music/Unscheduled_Shutdown.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m40_hush_haven_35k_16x9.mp4",
        "keiVibe": "tilt_chaos",
        "keiOutfitPack": "w3",
    },
    "M41_BIND30": {
        "hookTitle": "30 KILLS & CLUTCH ON BIND — WIN OR LOSE?",
        "bgmFile": "music/Before_the_First_Move.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m41_hush_bind_30k_16x9.mp4",
        "keiVibe": "chill_zen",
        "keiOutfitPack": "w3",
    },
    # OP12 (Dec 29 Trio)
    "M44_ABYSS27": {
        "hookTitle": "74% HEADSHOTS & CLUTCH ON ABYSS — WIN OR LOSE?",
        "bgmFile": "music/Midnight_at_the_Bamboo_Gate.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m44_hush_abyss_27k_16x9.mp4",
        "keiVibe": "hype_ace",
        "keiOutfitPack": "w3",
    },
    "M43_CORRODE27": {
        "hookTitle": "27 KILLS ON CORRODE — WIN OR LOSE?",
        "bgmFile": "music/Hardline_Extraction.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m43_hush_corrode_27k_16x9.mp4",
        "keiVibe": "tilt_chaos",
        "keiOutfitPack": "w3",
    },
    "M61_BIND23": {
        "hookTitle": "61% HEADSHOTS ON BIND — WIN OR LOSE?",
        "bgmFile": "music/Top_Row_Velocity.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m61_hush_bind_23k_16x9.mp4",
        "keiVibe": "throwback_vault",
        "keiOutfitPack": "w3",
    },
    # OP13 (Dec 23-28 Trio)
    "M57_SUMMIT26": {
        "hookTitle": "65% HS & 26 KILLS ON SUMMIT — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Of_A_Cloud.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m57_hush_summit_26k_16x9.mp4",
        "keiVibe": "chill_zen",
        "keiOutfitPack": "w3",
    },
    "M00_SUMMIT23": {
        "hookTitle": "23/13 & 52% HS ON SUMMIT — WIN OR LOSE?",
        "bgmFile": "music/White_Hot_Velocity.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m00_hush_summit_23k_16x9.mp4",
        "keiVibe": "hype_ace",
        "keiOutfitPack": "w3",
    },
    "M01_BIND23B": {
        "hookTitle": "23/13 HUSH ON BIND — WIN OR LOSE?",
        "bgmFile": "music/After_the_Power_Dies.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m01b_hush_bind_23k_16x9.mp4",
        "keiVibe": "throwback_vault",
        "keiOutfitPack": "w3",
    },
    # OP14 (Chamber + Hush + Skye Trio)
    "M66_CORRODE30": {
        "hookTitle": "30 KILLS CHAMBER ON CORRODE — WIN OR LOSE?",
        "bgmFile": "music/Severed_Power_Lines.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m66_chamber_corrode_30k_16x9.mp4",
        "keiVibe": "hype_ace",
        "keiOutfitPack": "w3",
    },
    "M65_LOTUS25": {
        "hookTitle": "25 KILLS ON LOTUS — WIN OR LOSE?",
        "bgmFile": "music/Turbo_Arcade_Runner.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m65_hush_lotus_25k_16x9.mp4",
        "keiVibe": "tilt_chaos",
        "keiOutfitPack": "w3",
    },
    "M51_SKYE17": {
        "hookTitle": "SKYE CLUTCH & 12 ASSISTS — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Of_A_Cloud.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m51_skye_haven_17k_16x9.mp4",
        "keiVibe": "chill_zen",
        "keiOutfitPack": "w3",
    },
    # OP15 (Week 4 Kei Debut!)
    "M67_SUNSET16": {
        "hookTitle": "56% HS ON SUNSET — WIN OR LOSE?",
        "bgmFile": "music/Velocity_Of_A_Cloud.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m67_hush_sunset_16k_16x9.mp4",
        "keiVibe": "hype_ace",
        "keiOutfitPack": "w4",
    },
    "M10_LOTUS20": {
        "hookTitle": "60% HS & 20 KILLS ON LOTUS — WIN OR LOSE?",
        "bgmFile": "music/Severed_Power_Lines.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m10b_hush_lotus_20k_16x9.mp4",
        "keiVibe": "tilt_chaos",
        "keiOutfitPack": "w4",
    },
    "M42_LOTUS14": {
        "hookTitle": "14/9 CLEAN LOTUS — WIN OR LOSE?",
        "bgmFile": "music/Top_Row_Velocity.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m42_hush_lotus_14k_16x9.mp4",
        "keiVibe": "chill_zen",
        "keiOutfitPack": "w4",
    },
    # OP16 (Cherry-picked top remaining comp matches — all 4 Week 4 Kei outfits!)
    "M34_HAVEN14": {
        "hookTitle": "57% HS & 4K ON HAVEN — WIN OR LOSE?",
        "bgmFile": "music/Turbo_Arcade_Runner.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m34_hush_haven_14k_16x9.mp4",
        "keiVibe": "hype_ace",
        "keiOutfitPack": "w4",
    },
    "M02_LOTUS17": {
        "hookTitle": "3K & 17 KILLS ON LOTUS — WIN OR LOSE?",
        "bgmFile": "music/Asfalto_Queima.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m02b_hush_lotus_17k_16x9.mp4",
        "keiVibe": "tilt_chaos",
        "keiOutfitPack": "w4",
    },
    "M06_LOTUS17W": {
        "hookTitle": "17/15 ON LOTUS (3×2K) — WIN OR LOSE?",
        "bgmFile": "music/Before_the_First_Move.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m06_hush_lotus_17k_16x9.mp4",
        "keiVibe": "chill_zen",
        "keiOutfitPack": "w4",
    },
    "M52_HAVEN16": {
        "hookTitle": "3K & 3×2K ON HAVEN — WIN OR LOSE?",
        "bgmFile": "music/Hardline_Extraction.mp3",
        "bgmVolume": 0.08,
        "outName": "op_m52_hush_haven_16k_16x9.mp4",
        "keiVibe": "throwback_vault",
        "keiOutfitPack": "w4",
    },
}


def ensure_bundle(rebuild: bool = False):
    if rebuild and BUNDLE_DIR.exists():
        shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
    if BUNDLE_DIR.exists() and (BUNDLE_DIR / "index.html").exists():
        print(f"[BUNDLE_REUSE] Reusing {BUNDLE_DIR}", flush=True)
        return True
    t0 = time.time()
    print("[BUNDLE_START] Creating Outplayed MatchRecap bundle on Y:...", flush=True)
    b = subprocess.run(
        ["npx.cmd", "remotion", "bundle", "src/index.ts", "--out-dir", str(BUNDLE_DIR)],
        cwd=str(PROJ),
        capture_output=True,
        text=True,
    )
    if b.returncode != 0:
        print(f"[BUNDLE_ERR] {b.stderr[-800:]}", flush=True)
        return False
    print(f"[BUNDLE_OK] Ready in {time.time()-t0:.1f}s", flush=True)
    return True


def render_match(tag: str, concurrency: int = 6):
    manifest_p = CLIPS_DIR / f"op_{tag}.json"
    if not manifest_p.exists():
        print(f"[MISS] {manifest_p} not found", flush=True)
        return False
    props = json.loads(manifest_p.read_text(encoding="utf-8"))
    ov = MATCH_OVERRIDES.get(tag, {})
    props["hookTitle"] = ov.get("hookTitle", f"{props['stats']['kills']} KILLS — WIN OR LOSE?")
    props["bgmFile"] = ov.get("bgmFile", "music/Velocity_Spike.mp3")
    props["bgmVolume"] = ov.get("bgmVolume", 0.08)
    if "keiVibe" in ov:
        props["keiVibe"] = ov["keiVibe"]
    if "keiOutfitPack" in ov:
        props["keiOutfitPack"] = ov["keiOutfitPack"]

    props_tmp = CLIPS_DIR / f"props_{tag}.json"
    props_tmp.write_text(json.dumps(props), encoding="utf-8")

    out_name = ov.get("outName", f"op_{tag.lower()}_recap_16x9.mp4")
    out_p = OUT_DIR / out_name
    t0 = time.time()
    print(f"[RENDER_START] {tag} -> {out_p} ({props['totalDurSec']:.1f}s)", flush=True)
    res = subprocess.run(
        [
            "npx.cmd", "remotion", "render", str(BUNDLE_DIR), "MatchRecap16x9", str(out_p),
            f"--props={props_tmp}", "--overwrite", *remotion_hw_args(concurrency=concurrency), "--timeout=120000",
        ],
        cwd=str(PROJ),
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        print(f"[RENDER_ERR] {tag}: {res.stderr[-800:]}", flush=True)
        return False
    mb = out_p.stat().st_size / (1024 * 1024)
    print(f"[RENDER_OK] {out_name} | {mb:.1f} MB | {time.time()-t0:.1f}s", flush=True)

    # Probe intro (1.2s), mid-match action (50%), late burst (85%), and outro reveal (last 2s)
    total = props["totalDurSec"]
    for i, sec in enumerate([1.2, total * 0.45, total * 0.85, total - 2.0]):
        img_p = VERIFY_DIR / f"{tag}_{i}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{sec:.1f}", "-i", str(out_p), "-frames:v", "1", "-vf", "scale=640:-1", "-q:v", "4", str(img_p)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--matches", nargs="+", default=["M03", "M11"])
    parser.add_argument("--rebuild-bundle", action="store_true")
    parser.add_argument("--cleanup", action="store_true")
    parser.add_argument("--concurrency", type=int, default=6, help="Remotion render concurrency (default: 6)")
    args = parser.parse_args()

    t_all = time.time()
    if not ensure_bundle(rebuild=args.rebuild_bundle):
        return
    ok = sum(1 for m in args.matches if render_match(m.upper(), concurrency=args.concurrency))
    if args.cleanup and BUNDLE_DIR.exists():
        shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
    print(f"DONE_OP_RENDER {ok}/{len(args.matches)} in {time.time()-t_all:.1f}s", flush=True)


if __name__ == "__main__":
    main()
