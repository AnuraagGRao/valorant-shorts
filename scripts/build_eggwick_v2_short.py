r"""
Eggwick v2 Short Builder (Kei OS // RadiCalzMad)
Takes any Outplayed clip from matches_0.json:
  1. Trims cleanly onto Y:\valorant-work\clips\ewv2_<tag>.mp4 (1080p60 BT.709 H.264)
  2. Extracts Track 2 (Mic) -> runs local auto_censor_whisper.py (word timestamps + 4-SFX soft-mute rotation)
  3. Mixes Track 1 (Game, untouched) + censored Track 2 (Mic) -> ewv2_<tag>_mix.wav
  4. Emits exact Remotion props JSON -> renders EggwickV2Short9x16 + 4 QA stills (540px)
"""

import argparse
import json
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path
import numpy as np

from ingest_outplayed import AGENT_NAMES, MAP_NAMES, is_comp_eligible_match, load_all_matches
from video_encode import h264_encode_args, remotion_hw_args

PROJ = Path(r"z:\Coding\Weekend Stuff\valorant-shorts")
CLIPS_DIR = Path(r"Y:\valorant-work\clips")
BUNDLE_DIR = Path(r"Y:\valorant-work\bundle_ewv2")
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\output\shorts")
VERIFY_DIR = Path(r"Y:\valorant-work\scan\ewv2_verify")
CLIPS_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)
VERIFY_DIR.mkdir(parents=True, exist_ok=True)


def load_stereo_f32(path: Path) -> tuple[int, np.ndarray]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        n_ch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if n_ch == 1:
        arr = np.repeat(arr[:, None], 2, axis=1)
    else:
        arr = arr.reshape(-1, n_ch)[:, :2]
    return sr, arr


def write_stereo_wav(path: Path, sr: int, arr: np.ndarray) -> None:
    np.clip(arr, -0.98, 0.98, out=arr)
    pcm = (arr * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--match", default="M03")
    parser.add_argument("--clip-idx", type=int, default=0)
    parser.add_argument("--tag", default="m03_c00")
    parser.add_argument("--badge", default="3K IN 4s... THEN THIS HAPPENED")
    parser.add_argument("--bgm", default="music/Full_Throttle_Logic.mp3")
    parser.add_argument("--model", default="auto")
    parser.add_argument("--language", default="en")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--cleanup", action="store_true")
    parser.add_argument("--allow-non-comp", action="store_true", help="Bypass comp-only / no-Deathmatch guard")
    parser.add_argument("--outro-sec", type=float, default=3.0, help="Animated Kei LIKE/SHARE/SUB outro duration (0 to disable)")
    parser.add_argument("--kei-vibe", choices=["hype_ace", "chill_zen", "throwback_vault", "tilt_chaos"], default=None, help="Override Kei pose/outfit vibe")
    parser.add_argument("--outfit-pack", choices=["w1", "w2", "w3", "w4"], default=None, help="Override Kei wardrobe pack (w1, w2, w3, w4)")
    parser.add_argument("--framing", choices=["classic", "zoom", "fullscreen"], default=None, help="Shorts gameplay framing mode")
    parser.add_argument("--recap-label", type=str, default=None, help="Headline for linked 16:9 full-match recap (e.g. 'FULL 34K SUNSET MATCH')")
    parser.add_argument("--outro-line", type=str, default=None, help="Optional Kei speech line on the outro card")
    args = parser.parse_args()

    m_idx = int(args.match.upper().lstrip("M"))
    data, _ = load_all_matches()
    match = data[m_idx]
    ok_comp, comp_why = is_comp_eligible_match(match)
    if not ok_comp and not args.allow_non_comp:
        raise SystemExit(f"[SKIP_NON_COMP] {args.match}: {comp_why} (Deathmatch/non-comp blocked; pass --allow-non-comp to override)")
    print(f"[MODE_OK] {args.match}: {comp_why}", flush=True)
    info = match["info"]
    mc = info["matchContext"]
    agent = AGENT_NAMES.get(info.get("agentKey", ""), info.get("agentKey", "").upper())
    map_name = MAP_NAMES.get(mc.get("map", ""), mc.get("map", "").upper())
    md = match["medias"][args.clip_idx]
    src = Path(md["path"])
    evs_raw = sorted([e for e in md.get("events", []) if e["type"] in ("kill", "death")], key=lambda x: x["time"])

    first_t = evs_raw[0]["time"] / 1000.0
    last_t = evs_raw[-1]["time"] / 1000.0
    ss = max(0.0, first_t - 2.4)
    end_s = min(md["endTime"] - md["startTime"] + 1.0, last_t + 1.9)
    dur = end_s - ss

    out_mp4 = CLIPS_DIR / f"ewv2_{args.tag}.mp4"
    print(f"[TRIM] {src.name} | {ss:.2f}s -> {ss+dur:.2f}s ({dur:.2f}s)", flush=True)
    # Keep all 3 audio tracks in trimmed MP4 so Whisper reads clean Track 2 (Mic)
    subprocess.run([
        "ffmpeg", "-y", "-v", "quiet",
        "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
        "-map", "0:v:0", "-map", "0:a:0", "-map", "0:a:1", "-map", "0:a:2",
        "-vf", "fps=60,scale=1920:1080,eq=contrast=1.08:saturation=1.18:brightness=0.01,format=yuv420p",
        *h264_encode_args(cq=18, preset="p4"),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        str(out_mp4),
    ], check=True)

    # Probe real trimmed duration
    r_dur = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", str(out_mp4)],
        capture_output=True, text=True, check=True
    )
    actual_dur = float(r_dur.stdout.strip())

    # 1) Censor isolated Track 2 (Radi's Mic -> hard mute + rotated SFX)
    censor_dir = CLIPS_DIR / f"ewv2_{args.tag}_censor"
    subprocess.run([
        sys.executable, str(PROJ / "scripts" / "auto_censor_whisper.py"),
        str(out_mp4), "--track", "2", "--hinglish", "--print-transcript",
        "--model", args.model, "--device", "auto",
        "--out-dir", str(censor_dir),
    ], check=True)

    # 2) Censor Track 1 (Game + in-game Valorant teammate VOIP -> soft -45 dB duck + rotated SFX)
    voip_dir = CLIPS_DIR / f"ewv2_{args.tag}_voip_censor"
    subprocess.run([
        sys.executable, str(PROJ / "scripts" / "auto_censor_whisper.py"),
        str(out_mp4), "--track", "1", "--mixed", "--hinglish", "--print-transcript",
        "--model", args.model, "--device", "auto", "--seed", "99",
        "--out-dir", str(voip_dir),
    ], check=True)

    # Mix censored Track 1 (Game+VOIP, 0.88) + surgically censored Track 2 (Mic, 1.15)
    sr_g, game_arr = load_stereo_f32(voip_dir / "censored_track.wav")
    sr_m, mic_arr = load_stereo_f32(censor_dir / "censored_track.wav")
    n = min(len(game_arr), len(mic_arr))
    mix_arr = game_arr[:n] * 0.88 + mic_arr[:n] * 1.15
    mix_wav = CLIPS_DIR / f"ewv2_{args.tag}_mix.wav"
    write_stereo_wav(mix_wav, sr_g, mix_arr)

    words = json.loads((censor_dir / "captions.json").read_text(encoding="utf-8"))
    censors = json.loads((censor_dir / "censors.json").read_text(encoding="utf-8"))
    voip_censors = json.loads((voip_dir / "censors.json").read_text(encoding="utf-8"))

    events = []
    death_freeze = None
    silence_windows = []
    for e in evs_raw:
        et = round(max(0.0, min(actual_dur - 0.1, e["time"] / 1000.0 - ss)), 2)
        events.append({"t": et, "type": e["type"]})
        if e["type"] == "death":
            death_freeze = et
            silence_windows.append({"start": round(max(0.0, et - 0.15), 2), "end": round(actual_dur, 2)})

    from datetime import datetime
    ts_ms = match.get("startTime", 0)
    date_label = datetime.fromtimestamp(ts_ms / 1000.0).strftime("%b %d, %Y").upper() if ts_ms else "DEC 23, 2026"

    kills_n = sum(1 for e in events if e["type"] == "kill")
    default_vibe = "tilt_chaos" if death_freeze is not None else ("hype_ace" if kills_n >= 4 else "throwback_vault")
    resolved_vibe = args.kei_vibe or default_vibe
    total_k = int(info.get("killCount", kills_n))
    auto_recap_label = args.recap_label if args.recap_label is not None else f"FULL {total_k}K {map_name} MATCH"

    props = {
        "clipFile": f"y_clips/ewv2_{args.tag}.mp4",
        "audioFile": f"y_clips/ewv2_{args.tag}_mix.wav",
        "durationSec": round(actual_dur, 2),
        "outroSec": round(max(0.0, args.outro_sec), 2),
        "bgmFile": args.bgm,
        "bgmVolume": 0.21,
        "hookDelaySec": 0.35,
        "agent": agent,
        "map": map_name,
        "dateLabel": date_label,
        "badge": args.badge,
        "events": events,
        "words": words,
        "silenceWindows": silence_windows,
        "showKillfeedPip": True,
        "keiVibe": resolved_vibe,
        **({"keiOutfitPack": args.outfit_pack} if args.outfit_pack else {}),
        **({"framingMode": args.framing} if args.framing else {}),
        **({"recapLabel": auto_recap_label} if auto_recap_label else {}),
        **({"outroLine": args.outro_line} if args.outro_line else {}),
        **({"deathFreezeSec": death_freeze} if death_freeze is not None else {}),
    }
    props_p = CLIPS_DIR / f"ewv2_{args.tag}_props.json"
    props_p.write_text(json.dumps(props, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[PROPS] {props_p} | dur={actual_dur:.2f}s | words={len(words)} | mic_censors={len(censors)} | voip_censors={len(voip_censors)} | deathFreeze={death_freeze}", flush=True)

    if args.render:
        t0 = time.time()
        if BUNDLE_DIR.exists():
            shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
        print("[BUNDLE_START] Building Eggwick v2 bundle on Y:...", flush=True)
        b = subprocess.run(
            ["npx.cmd", "remotion", "bundle", "src/index.ts", "--out-dir", str(BUNDLE_DIR)],
            cwd=str(PROJ), capture_output=True, text=True,
        )
        if b.returncode != 0:
            print(f"[BUNDLE_ERR] {b.stderr[-800:]}", flush=True)
            return
        print(f"[BUNDLE_OK] {time.time()-t0:.1f}s", flush=True)

        out_short = OUT_DIR / f"ewv2_{args.tag}_9x16.mp4"
        res = subprocess.run([
            "npx.cmd", "remotion", "render", str(BUNDLE_DIR), "EggwickV2Short9x16", str(out_short),
            f"--props={props_p}", "--overwrite", *remotion_hw_args(concurrency=6), "--timeout=120000",
        ], cwd=str(PROJ), capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[RENDER_ERR] {res.stderr[-800:]}", flush=True)
            return
        mb = out_short.stat().st_size / (1024 * 1024)
        print(f"[RENDER_OK] {out_short.name} | {mb:.1f} MB | {time.time()-t0:.1f}s", flush=True)

        # Grab 4 compact QA frames (cold open, kill 2, mid/kill 3, death freeze)
        probes = [0.2, 3.2, 6.8, max(0.5, actual_dur - 1.0)]
        for i, sec in enumerate(probes):
            img_p = VERIFY_DIR / f"{args.tag}_{i}.jpg"
            subprocess.run([
                "ffmpeg", "-y", "-ss", f"{sec:.2f}", "-i", str(out_short),
                "-frames:v", "1", "-vf", "scale=540:-1", "-q:v", "4", str(img_p)
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if args.cleanup and BUNDLE_DIR.exists():
            shutil.rmtree(BUNDLE_DIR, ignore_errors=True)
        print("DONE_EWV2", flush=True)


if __name__ == "__main__":
    main()
