r"""
Shared-Bundle Batch Builder for Eggwick v2 9:16 Shorts (Kei OS // RadiCalzMad)
Prepares props + isolated censored Mic/Game audio mixes for multiple Outplayed clips,
builds ONE shared Remotion bundle on Y:\valorant-work\bundle_ewv2, renders all Shorts,
and captures compact 540px QA stills.
"""

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from video_encode import remotion_hw_args

PROJ = Path(r"z:\Coding\Weekend Stuff\valorant-shorts")
CLIPS_DIR = Path(r"Y:\valorant-work\clips")
BUNDLE_DIR = Path(r"Y:\valorant-work\bundle_ewv2")
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\output\shorts")
VERIFY_DIR = Path(r"Y:\valorant-work\scan\ewv2_verify")
OUT_DIR.mkdir(parents=True, exist_ok=True)
VERIFY_DIR.mkdir(parents=True, exist_ok=True)

BATCH_M03 = [
    ("M03", 0,  "m03_c00", "3K IN 4s... THEN THIS HAPPENED", "music/Full_Throttle_Logic.mp3"),
    ("M03", 1,  "m03_c01", "HUSH 3K ON ABYSS",               "music/Asfalto_Queima.mp3"),
    ("M03", 7,  "m03_c07", "CLEAN 3K HOLD ON ABYSS",         "music/Velocity_Spike.mp3"),
    ("M03", 9,  "m03_c09", "FAST 3K SWEEP ON ABYSS",         "music/Asfalto_Quente.mp3"),
    ("M03", 24, "m03_c24", "3K TO CLOSE OUT 36 KILLS",       "music/Before_the_Match.mp3"),
]

BATCH_2 = [
    ("M10", 13, "m10_c13", "HUSH 4K ON CORRODE",             "music/Velocity_Spike.mp3"),
    ("M01", 21, "m01_c21", "CHAMBER 3K... THEN KARMA",       "music/Full_Throttle_Logic.mp3"),
    ("M10", 6,  "m10_c06", "3K HOLD... ALMOST GOT AWAY",     "music/Asfalto_Queima.mp3"),
    ("M02", 4,  "m02_c04", "HUSH 3K ON LOTUS",               "music/Asfalto_Quente.mp3"),
    ("M09", 7,  "m09_c07", "FAST 3K ON ABYSS",               "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M11", 22, "m11_c22", "REYNA 3K ON SUNSET",             "music/Before_the_Match.mp3"),
]


BATCH_3 = [
    ("M01", 13, "m01_c13", "CHAMBER 3K ON HAVEN",          "music/Velocity_Spike.mp3"),
    ("M02", 2,  "m02_c02", "HUSH 3K ON LOTUS",             "music/Asfalto_Queima.mp3"),
    ("M02", 13, "m02_c13", "HUSH 3K HOLD ON LOTUS",        "music/Full_Throttle_Logic.mp3"),
    ("M09", 17, "m09_c17", "HUSH 3K ON ABYSS",             "music/Asfalto_Quente.mp3"),
    ("M07", 1,  "m07_c01", "HUSH 3K AT 10 HP ON BIND",     "music/Before_the_Match.mp3"),
    ("M01", 6,  "m01_c06", "CHAMBER 3K... THEN DEATH",     "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M08", 3,  "m08_c03", "0.2s DOUBLE TO WIN ROUND",     "music/Velocity_Spike.mp3"),
    ("M02", 24, "m02_c24", "0.4s DOUBLE ON LOTUS",         "music/Full_Throttle_Logic.mp3"),
]


BATCH_4 = [
    ("M00", 23, "b4_m00_c23", "HUSH 4K ON SUMMIT",             "music/Velocity_Spike.mp3"),
    ("M04", 0,  "b4_m04_c00", "HUSH 4K ON CORRODE",            "music/Asfalto_Queima.mp3"),
    ("M05", 4,  "b4_m05_c04", "4K SWEEP ON SUMMIT",            "music/Full_Throttle_Logic.mp3"),
    ("M03", 18, "b4_m03_c18", "39-KILL BIND: HUSH 4K",         "music/Asfalto_Quente.mp3"),
    ("M03", 9,  "b4_m03_c09", "4K ON BIND... THEN KARMA",      "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M03", 16, "b4_m03_c16", "3K IN 4.0s ON BIND",            "music/Velocity_Spike.mp3"),
    ("M07", 14, "b4_m07_c14", "3K IN 4.9s... THEN DEATH",      "music/Before_the_Match.mp3"),
    ("M01", 23, "b4_m01_c23", "0.1s INSTANT DOUBLE ON BIND",   "music/Full_Throttle_Logic.mp3"),
]


BATCH_5 = [
    ("M09", 19, "b5_m09_c19", "6K ACE IN 13.8s ON SUNSET",    "music/Velocity_Spike.mp3"),
    ("M08", 25, "b5_m08_c25", "4K IN 9.8s ON CORRODE",        "music/Asfalto_Queima.mp3"),
    ("M11", 15, "b5_m11_c15", "HUSH 4K ON CORRODE",           "music/Full_Throttle_Logic.mp3"),
    ("M08", 6,  "b5_m08_c06", "HUSH 4K HOLD ON CORRODE",      "music/Asfalto_Quente.mp3"),
    ("M11", 3,  "b5_m11_c03", "4K SWEEP ON CORRODE",          "music/Before_the_Match.mp3"),
    ("M10", 11, "b5_m10_c11", "4K ON LOTUS... THEN KARMA",    "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M15", 4,  "b5_m15_c04", "3K IN 4.5s ON SUNSET",         "music/Velocity_Spike.mp3"),
    ("M32", 8,  "b5_m32_c08", "3K IN 5.6s ON SUNSET",         "music/Full_Throttle_Logic.mp3"),
]


BATCH_6 = [
    ("M11", 8,  "b6_m11_c08", "3K IN 7.8s ON CORRODE",        "music/Velocity_Spike.mp3"),
    ("M41", 21, "b6_m41_c21", "3K IN 7.8s ON HAVEN",          "music/Asfalto_Queima.mp3"),
    ("M33", 15, "b6_m33_c15", "3K ON HAVEN... THEN KARMA",    "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M38", 19, "b6_m38_c19", "SKYE 3K ON HAVEN",             "music/Full_Throttle_Logic.mp3"),
    ("M39", 16, "b6_m39_c16", "OMEN 3K ON ABYSS",             "music/Asfalto_Quente.mp3"),
    ("M09", 22, "b6_m09_c22", "0.3s INSTANT DOUBLE",          "music/Velocity_Spike.mp3"),
    ("M15", 14, "b6_m15_c14", "0.8s DOUBLE ON SUNSET",        "music/Before_the_Match.mp3"),
    ("M15", 29, "b6_m15_c29", "1.0s DOUBLE ON SUNSET",        "music/Full_Throttle_Logic.mp3"),
]


BATCH_7 = [
    ("M10", 17, "b7_m10_c17", "3K ON LOTUS... THEN KARMA",    "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M31", 3,  "b7_m31_c03", "42K GAME: 3K THEN DEATH",      "music/Asfalto_Queima.mp3"),
    ("M31", 26, "b7_m31_c26", "42-KILL LOTUS: HUSH 3K",       "music/Velocity_Spike.mp3"),
    ("M15", 12, "b7_m15_c12", "34K GAME: 3K THEN KARMA",      "music/Full_Throttle_Logic.mp3"),
    ("M35", 18, "b7_m35_c18", "HUSH 3K ON SUNSET",            "music/Asfalto_Quente.mp3"),
    ("M11", 17, "b7_m11_c17", "HUSH 3K ON CORRODE",           "music/Before_the_Match.mp3"),
    ("M41", 15, "b7_m41_c15", "29-KILL HAVEN: HUSH 3K",       "music/Velocity_Spike.mp3"),
    ("M12", 7,  "b7_m12_c07", "28K BIND: 3K THEN KARMA",      "music/Full_Throttle_Logic.mp3"),
]


BATCH_8 = [
    ("M34", 6,  "b8_m34_c06", "4K IN 13.0s ON HAVEN",         "music/Velocity_Spike.mp3"),
    ("M30", 31, "b8_m30_c31", "38-KILL LOTUS: HUSH 4K",       "music/Asfalto_Queima.mp3"),
    ("M33", 4,  "b8_m33_c04", "4K ON SUMMIT... THEN KARMA",   "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M36", 17, "b8_m36_c17", "3K IN 4.8s... THEN DEATH",     "music/Full_Throttle_Logic.mp3"),
    ("M30", 15, "b8_m30_c15", "38K LOTUS: 3K IN 11.5s",       "music/Asfalto_Quente.mp3"),
    ("M30", 16, "b8_m30_c16", "38K LOTUS: HUSH 3K HOLD",      "music/Before_the_Match.mp3"),
    ("M36", 9,  "b8_m36_c09", "HUSH 3K ON SUNSET",            "music/Velocity_Spike.mp3"),
    ("M30", 26, "b8_m30_c26", "0.9s DOUBLE ON LOTUS",         "music/Full_Throttle_Logic.mp3"),
]


BATCH_9 = [
    ("M49", 15, "b9_m49_c15", "26K BIND: HUSH 4K",            "music/Velocity_Spike.mp3"),
    ("M49", 4,  "b9_m49_c04", "3K ON BIND... THEN KARMA",     "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M49", 13, "b9_m49_c13", "26K BIND: HUSH 3K",            "music/Asfalto_Queima.mp3"),
    ("M50", 11, "b9_m50_c11", "30-KILL SUMMIT: HUSH 4K",      "music/Full_Throttle_Logic.mp3"),
    ("M50", 6,  "b9_m50_c06", "30K SUMMIT: FAST 2K",          "music/Asfalto_Quente.mp3"),
    ("M50", 2,  "b9_m50_c02", "CLEAN 2K ON SUMMIT",           "music/Before_the_Match.mp3"),
    ("M50", 29, "b9_m50_c29", "30K SUMMIT: 2K HOLD",          "music/Velocity_Spike.mp3"),
    ("M50", 17, "b9_m50_c17", "HUSH 2K ON SUMMIT",            "music/Asfalto_Queima.mp3"),
]


BATCH_10 = [
    ("M13", 26, "b10_m13_c26", "24K LOTUS: HUSH 3K",          "music/Velocity_Spike.mp3"),
    ("M07", 19, "b10_m07_c19", "59% HS BIND: FAST 2K",        "music/Asfalto_Queima.mp3"),
    ("M07", 8,  "b10_m07_c08", "27K BIND: CLEAN 2K HOLD",     "music/Full_Throttle_Logic.mp3"),
    ("M07", 6,  "b10_m07_c06", "2K ON BIND... THEN KARMA",    "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M05", 9,  "b10_m05_c09", "26K SUMMIT: FAST 2K",         "music/Asfalto_Quente.mp3"),
    ("M05", 20, "b10_m05_c20", "26K SUMMIT: CLEAN 2K",        "music/Before_the_Match.mp3"),
    ("M13", 22, "b10_m13_c22", "24K LOTUS: CLEAN 2K",         "music/Velocity_Spike.mp3"),
    ("M13", 10, "b10_m13_c10", "2K ON LOTUS... THEN DEATH",   "music/Full_Throttle_Logic.mp3"),
]


BATCH_11 = [
    ("M60", 3,  "b11_m60_c03", "5K ACE IN 5.3s ON SUNSET",      "music/Severed_Power_Lines.mp3"),
    ("M60", 14, "b11_m60_c14", "42K REYNA: 3K IN 3.0s",         "music/Controller_Disconnected.mp3"),
    ("M60", 9,  "b11_m60_c09", "3K ON SUNSET... THEN KARMA",    "music/Turbo_Arcade_Runner.mp3"),
    ("M40", 22, "b11_m40_c22", "35K HAVEN: HUSH 4K",            "music/White_Hot_Velocity.mp3"),
    ("M40", 2,  "b11_m40_c02", "35K HAVEN: 3K IN 5.7s",         "music/Hardline_Extraction.mp3"),
    ("M40", 6,  "b11_m40_c06", "35K HAVEN: FAST 2K",            "music/After_the_Power_Dies.mp3"),
    ("M41", 2,  "b11_m41_c02", "30K BIND: HUSH 4K",             "music/Heat_of_the_Closing_Gate.mp3"),
    ("M41", 22, "b11_m41_c22", "30K BIND: HUSH 3K",             "music/Top_Row_Velocity.mp3"),
]


BATCH_12 = [
    ("M61", 19, "b12_m61_c19", "61% HS BIND: HUSH 4K",          "music/Top_Row_Velocity.mp3"),
    ("M44", 12, "b12_m44_c12", "3K ON ABYSS... THEN KARMA",     "music/Midnight_at_the_Bamboo_Gate.mp3"),
    ("M44", 24, "b12_m44_c24", "74% HS ABYSS: HUSH 3K",         "music/Severed_Power_Lines.mp3"),
    ("M44", 11, "b12_m44_c11", "0.8s DOUBLE ON ABYSS",          "music/Controller_Disconnected.mp3"),
    ("M43", 7,  "b12_m43_c07", "27K CORRODE: HUSH 3K",          "music/Hardline_Extraction.mp3"),
    ("M57", 3,  "b12_m57_c03", "65% HS SUMMIT: HUSH 3K",        "music/Velocity_Of_A_Cloud.mp3"),
    ("M00", 18, "b12_m00_c18", "23K SUMMIT: HUSH 3K",           "music/White_Hot_Velocity.mp3"),
    ("M01", 19, "b12_m01_c19", "23K BIND: HUSH 3K",             "music/After_the_Power_Dies.mp3"),
]


BATCH_13 = [
    ("M66", 18, "b13_m66_c18", "30K CORRODE: CHAMBER 4K",       "music/Severed_Power_Lines.mp3"),
    ("M66", 2,  "b13_m66_c02", "30K CORRODE: CHAMBER 3K",       "music/Controller_Disconnected.mp3"),
    ("M66", 28, "b13_m66_c28", "CHAMBER 2K ON CORRODE",         "music/White_Hot_Velocity.mp3"),
    ("M65", 2,  "b13_m65_c02", "25K LOTUS: 3K IN 5.6s",         "music/Turbo_Arcade_Runner.mp3"),
    ("M65", 5,  "b13_m65_c05", "25K LOTUS: HUSH 3K",            "music/Hardline_Extraction.mp3"),
    ("M65", 19, "b13_m65_c19", "1.2s DOUBLE... THEN KARMA",     "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M51", 14, "b13_m51_c14", "1.5s SKYE DOUBLE ON HAVEN",     "music/Velocity_Of_A_Cloud.mp3"),
    ("M51", 16, "b13_m51_c16", "SKYE 2K... THEN KARMA",         "music/Top_Row_Velocity.mp3"),
]


BATCH_14 = [
    ("M67", 7,  "b14_m67_c07", "3K ON SUNSET... THEN KARMA",     "music/The_Sudden_Trip_Downstairs.mp3"),
    ("M67", 4,  "b14_m67_c04", "56% HS SUNSET: CLEAN 2K",       "music/Velocity_Of_A_Cloud.mp3"),
    ("M67", 9,  "b14_m67_c09", "HUSH 2K HOLD ON SUNSET",        "music/Top_Row_Velocity.mp3"),
    ("M10", 10, "b14_m10_c10", "60% HS LOTUS: 2.0s DOUBLE",     "music/Severed_Power_Lines.mp3"),
    ("M42", 12, "b14_m42_c12", "1.6s DOUBLE... THEN KARMA",     "music/Controller_Disconnected.mp3"),
    ("M42", 15, "b14_m42_c15", "FAST 2K ON LOTUS",              "music/White_Hot_Velocity.mp3"),
    ("M42", 0,  "b14_m42_c00", "CLEAN 2K HOLD ON LOTUS",        "music/Hardline_Extraction.mp3"),
    ("M42", 10, "b14_m42_c10", "HUSH 2K ON LOTUS",              "music/After_the_Power_Dies.mp3"),
]


BATCH_15 = [
    ("M34", 6,  "b15_m34_c06", "57% HS HAVEN: INSANE 4K",       "music/Turbo_Arcade_Runner.mp3"),
    ("M34", 5,  "b15_m34_c05", "2K ON HAVEN... THEN KARMA",     "music/Velocity_Spike.mp3"),
    ("M02", 16, "b15_m02_c16", "17K LOTUS: CLEAN 3K",           "music/Asfalto_Queima.mp3"),
    ("M02", 9,  "b15_m02_c09", "2K ON LOTUS... THEN DEATH",     "music/Severed_Power_Lines.mp3"),
    ("M06", 15, "b15_m06_c15", "2.3s DOUBLE ON LOTUS",          "music/Before_the_First_Move.mp3"),
    ("M06", 9,  "b15_m06_c09", "CLEAN 2K HOLD ON LOTUS",        "music/Velocity_Of_A_Cloud.mp3"),
    ("M52", 15, "b15_m52_c15", "3K ON HAVEN... THEN KARMA",     "music/Hardline_Extraction.mp3"),
    ("M52", 8,  "b15_m52_c08", "5.0s DOUBLE ON HAVEN",          "music/Top_Row_Velocity.mp3"),
]


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", choices=["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15"], default="1")
    parser.add_argument("--outfit-pack", choices=["w1", "w2", "w3", "w4"], default=None, help="Override Kei wardrobe pack for all clips in batch")
    parser.add_argument("--framing", choices=["classic", "zoom", "fullscreen"], default=None, help="Shorts gameplay framing mode")
    parser.add_argument("--skip-existing-prep", action="store_true", help="Reuse clips whose .mp4, _mix.wav, and _props.json already exist")
    parser.add_argument("--skip-existing-render", action="store_true", help="Skip Remotion render if output MP4 already exists (>2MB)")
    parser.add_argument("--concurrency", type=int, default=6, help="Remotion render concurrency (default: 6)")
    args = parser.parse_args()
    batches = {"1": BATCH_M03, "2": BATCH_2, "3": BATCH_3, "4": BATCH_4, "5": BATCH_5, "6": BATCH_6, "7": BATCH_7, "8": BATCH_8, "9": BATCH_9, "10": BATCH_10, "11": BATCH_11, "12": BATCH_12, "13": BATCH_13, "14": BATCH_14, "15": BATCH_15}
    jobs = batches[args.batch]

    t_all = time.time()
    # 1. Prep all trimmed clips + Whisper censored Mic + mixed WAV + props JSON
    prepared = []
    for match, idx, tag, badge, bgm in jobs:
        props_p = CLIPS_DIR / f"ewv2_{tag}_props.json"
        has_prep = props_p.exists() and (CLIPS_DIR / f"ewv2_{tag}.mp4").exists() and (CLIPS_DIR / f"ewv2_{tag}_mix.wav").exists()
        if (tag == "m03_c00" or args.skip_existing_prep) and has_prep:
            print(f"[REUSE_PROPS] {tag}", flush=True)
        else:
            print(f"\n[PREP] {match} clip[{idx}] -> {tag}", flush=True)
            cmd = [
                sys.executable, str(PROJ / "scripts" / "build_eggwick_v2_short.py"),
                "--match", match, "--clip-idx", str(idx), "--tag", tag,
                "--badge", badge, "--bgm", bgm, "--model", "auto", "--language", "en",
            ]
            if args.outfit_pack:
                cmd.extend(["--outfit-pack", args.outfit_pack])
            if args.framing:
                cmd.extend(["--framing", args.framing])
            res = subprocess.run(cmd, cwd=str(PROJ))
            if res.returncode != 0:
                print(f"[PREP_ERR] {tag}", flush=True)
                continue
        prepared.append((tag, props_p))

    if not prepared:
        print("NO_PREPARED_CLIPS", flush=True)
        return

    # 2. Build ONE shared bundle on Y: (includes all ewv2_*.mp4 and ewv2_*_mix.wav)
    if BUNDLE_DIR.exists():
        shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
    t_b = time.time()
    print("\n[BUNDLE_START] Building shared Eggwick v2 bundle on Y:...", flush=True)
    b = subprocess.run(
        ["npx.cmd", "remotion", "bundle", "src/index.ts", "--out-dir", str(BUNDLE_DIR)],
        cwd=str(PROJ), capture_output=True, text=True,
    )
    if b.returncode != 0:
        print(f"[BUNDLE_ERR] {b.stderr[-800:]}", flush=True)
        return
    print(f"[BUNDLE_OK] Ready in {time.time()-t_b:.1f}s", flush=True)

    # 3. Render every Short from the shared bundle
    ok = 0
    for tag, props_p in prepared:
        props = json.loads(props_p.read_text(encoding="utf-8"))
        dur = float(props["durationSec"]) + float(props.get("outroSec", 0.0))
        out_p = OUT_DIR / f"ewv2_{tag}_9x16.mp4"
        if args.skip_existing_render and out_p.exists() and out_p.stat().st_size > 2 * 1024 * 1024:
            print(f"[SKIP_RENDERED] {out_p.name} ({out_p.stat().st_size / (1024*1024):.1f} MB)", flush=True)
            ok += 1
            continue
        t0 = time.time()
        print(f"[RENDER_START] {tag} ({dur:.2f}s) -> {out_p.name}", flush=True)
        r = subprocess.run([
            "npx.cmd", "remotion", "render", str(BUNDLE_DIR), "EggwickV2Short9x16", str(out_p),
            f"--props={props_p}", "--overwrite", *remotion_hw_args(concurrency=args.concurrency), "--timeout=120000",
        ], cwd=str(PROJ), capture_output=True, text=True)
        if r.returncode != 0:
            print(f"[RENDER_ERR] {tag}: {r.stderr[-600:]}", flush=True)
            continue
        mb = out_p.stat().st_size / (1024 * 1024)
        print(f"[RENDER_OK] {out_p.name} | {mb:.1f} MB | {time.time()-t0:.1f}s", flush=True)
        ok += 1
        # Grab 3 compact 540px verification stills (hook, mid/multikill, tail)
        for i, sec in enumerate([dur * 0.25, dur * 0.55, max(0.5, dur - 1.1)]):
            img_p = VERIFY_DIR / f"{tag}_v2_{i}.jpg"
            subprocess.run([
                "ffmpeg", "-y", "-ss", f"{sec:.2f}", "-i", str(out_p),
                "-frames:v", "1", "-vf", "scale=540:-1", "-q:v", "4", str(img_p)
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
    print(f"\nDONE_EWV2_BATCH {ok}/{len(prepared)} in {time.time()-t_all:.1f}s", flush=True)


if __name__ == "__main__":
    main()
