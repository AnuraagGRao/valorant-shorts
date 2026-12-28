r"""
K-Crew Stream 99 Pilot Recap Builder (Kei OS // RadiCalzMad)
Assembles the 7 verified native SDR bt709 1080p60 slices from Stream 99
(gqNEKiN-wSw, 2026-12-11, 4.7 hrs — Tetr.io skipped!) into a tight ~4-min
16:9 recap with crisp lower-left chapter pills, runs local Whisper Hinglish
auto-censor (--mixed -28 dB duck + 4-SFX soft-mute rotation), and writes
final MP4 + QA frames + transcript/censor report.
"""

import json
import subprocess
import sys
from pathlib import Path

from video_encode import h264_encode_args

PROJ = Path(r"z:\Coding\Weekend Stuff\valorant-shorts")
SLICE_DIR = Path(r"Y:\valorant-work\vod_pilot\gqNEKiN-wSw_slices")
WORK_DIR = Path(r"Y:\valorant-work\vod_pilot\s99_build")
WORK_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4 = Path(r"z:\Coding\Weekend Stuff\output\shorts\kcrew_stream99_pilot_16x9.mp4")
VERIFY_DIR = Path(r"Y:\valorant-work\scan\kcrew_verify")
VERIFY_DIR.mkdir(parents=True, exist_ok=True)

# (filename, start_sec, dur_sec_or_None, kicker, title) — ZERO dead lobby/idle air!
CHAPTERS = [
    ("01_bind_clutch.mp4",     0.0,  None, "STREAM 99  //  DEC 11, 2026", "BIND — 25/17/8 CLUTCH ATTEMPT"),
    ("02_corrode_victory.mp4", 10.0, 3.5,  "COMPETITIVE  //  MAP - BIND", "MATCH MVP (452) — 9-13 DEFEAT"),
    ("03_abyss_thrifty.mp4",   0.0,  None, "MATCH 3  //  ABYSS",          "SKYE — DOWN 1-5"),
    ("04_corrode2_won.mp4",    0.0,  None, "MATCH 5  //  CORRODE",        "HUSH — 11-2 STOMP"),
    ("06_summit_fight.mp4",    0.0,  None, "MATCH 7  //  SUMMIT",         "12-7 MATCH POINT"),
    ("07_lotus_clutch.mp4",    0.0,  None, "MATCH 8  //  LOTUS",          "4-11 LOBBY CHAOS"),
    ("08_plat3_rr.mp4",        0.0,  25.0, "END OF STREAM  //  LOTUS",    "4-13 DEFEAT — GG GO NEXT"),
]


def esc(txt: str) -> str:
    return txt.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace(",", "\\,")


def main():
    font = r"C\:/Windows/Fonts/arialbd.ttf"
    segs = []
    for i, (fname, ss_sec, dur_sec, kicker, title) in enumerate(CHAPTERS):
        src = SLICE_DIR / fname
        if not src.exists():
            raise FileNotFoundError(src)
        seg = WORK_DIR / f"seg_{i:02d}.mp4"
        pill_end = min(5.2, (dur_sec - 0.15) if dur_sec else 5.2)
        # Clean SDR bt709 + subtle crisp punch + lower-left chapter pill
        vf = (
            "fps=60,scale=1920:1080,eq=contrast=1.06:saturation=1.14,"
            f"drawbox=x=40:y=926:w=680:h=102:color=0x0b0f18@0.82:t=fill:enable='between(t,0.1,{pill_end:.2f})',"
            f"drawbox=x=40:y=926:w=8:h=102:color=0x00e8ff@0.95:t=fill:enable='between(t,0.1,{pill_end:.2f})',"
            f"drawtext=fontfile='{font}':text='{esc(kicker)}':x=66:y=944:fontsize=20:fontcolor=0xffc43d:enable='between(t,0.1,{pill_end:.2f})',"
            f"drawtext=fontfile='{font}':text='{esc(title)}':x=66:y=972:fontsize=30:fontcolor=white:enable='between(t,0.1,{pill_end:.2f})',"
            "format=yuv420p"
        )
        print(f"[SEG {i+1}/{len(CHAPTERS)}] {fname} (ss={ss_sec} dur={dur_sec}) -> {title}", flush=True)
        cmd = ["ffmpeg", "-y", "-v", "error"]
        if ss_sec > 0:
            cmd += ["-ss", f"{ss_sec:.2f}"]
        cmd += ["-i", str(src)]
        if dur_sec is not None:
            cmd += ["-t", f"{dur_sec:.2f}"]
        cmd += [
            "-vf", vf,
            *h264_encode_args(cq=19, preset="p4"),
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(seg),
        ]
        subprocess.run(cmd, check=True)
        segs.append(seg)

    concat_txt = WORK_DIR / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{s.as_posix()}'" for s in segs), encoding="utf-8")
    raw_concat = WORK_DIR / "s99_concat.mp4"
    print("[CONCAT] Stitching 7 chapters...", flush=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", str(raw_concat),
    ], check=True)

    # Run local Whisper Hinglish auto-censor on mixed stream audio (--track 0 --mixed)
    censor_dir = WORK_DIR / "censor"
    print("[CENSOR] Running auto_censor_whisper.py --mixed on full recap audio...", flush=True)
    subprocess.run([
        sys.executable, str(PROJ / "scripts" / "auto_censor_whisper.py"),
        str(raw_concat), "--track", "0", "--mixed", "--hinglish",
        "--model", "small",
        "--out-dir", str(censor_dir),
    ], check=True)

    censored_wav = censor_dir / "censored_track.wav"
    print(f"[MUX] Finalizing {OUT_MP4.name}...", flush=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(raw_concat), "-i", str(censored_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart",
        str(OUT_MP4),
    ], check=True)

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", str(OUT_MP4)],
        text=True,
    ).strip())
    mb = OUT_MP4.stat().st_size / 1048576
    censors = json.loads((censor_dir / "censors.json").read_text(encoding="utf-8"))
    words = json.loads((censor_dir / "captions.json").read_text(encoding="utf-8"))
    print(f"\n[DONE_KCREW] {OUT_MP4.name} | {dur:.1f}s | {mb:.1f} MB | words={len(words)} | censors={len(censors)}")
    if censors:
        print("[CENSORS]", json.dumps(censors, indent=2))

    # Grab 4 compact QA frames (chapter 1 pill, MVP scoreboard, Match Point Summit, Finale Defeat)
    for idx, t in enumerate([1.5, 48.0, 140.0, max(1.0, dur - 12.0)]):
        subprocess.run([
            "ffmpeg", "-y", "-v", "quiet", "-ss", f"{t:.1f}", "-i", str(OUT_MP4),
            "-frames:v", "1", "-vf", "scale=640:-1", "-q:v", "4", str(VERIFY_DIR / f"s99_{idx}.jpg"),
        ])
    print(f"[QA_FRAMES] Saved 4 frames -> {VERIFY_DIR}")


if __name__ == "__main__":
    main()
