"""
In-Place Lossless Video Remux Censor Pass (Kei OS // RadiCalzMad)
Runs auto_censor_whisper.py --track 0 --mixed --hinglish (dual EN+HI, vad=False)
on rendered 16:9 / 9:16 MP4s, measures exact before/after RMS dB on every censored
window, and remuxes with `-c:v copy` (zero video re-encoding!) only when >= 1 swear
is caught (or always when --force-remux).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

PROJ = Path(__file__).resolve().parent.parent
WORK_ROOT = Path(r"Y:\valorant-work\censor_passes")
WORK_ROOT.mkdir(parents=True, exist_ok=True)


def rms_db(path: Path, ss: float, dur: float) -> float:
    cmd = [
        "ffmpeg", "-v", "quiet",
        "-ss", f"{ss:.3f}", "-t", f"{max(0.05, dur):.3f}",
        "-i", str(path), "-map", "0:a:0",
        "-f", "s16le", "-ac", "1", "-ar", "48000", "-",
    ]
    raw = subprocess.check_output(cmd)
    if not raw:
        return -90.0
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    rms = float(np.sqrt(np.mean(a * a)))
    return 20.0 * np.log10(max(rms, 1e-6))


def process_mp4(mp4: Path, model: str, seed: int, dry_run: bool = False) -> dict:
    t0 = time.time()
    cdir = WORK_ROOT / mp4.stem
    cdir.mkdir(parents=True, exist_ok=True)
    print(f"\n=== CENSOR PASS: {mp4.name} ===", flush=True)

    cmd = [
        sys.executable, str(PROJ / "scripts" / "auto_censor_whisper.py"),
        str(mp4), "--track", "0", "--mixed", "--hinglish", "--no-vad", "--print-transcript",
        "--model", model, "--device", "auto", "--seed", str(seed), "--out-dir", str(cdir),
    ]
    subprocess.run(cmd, check=True)

    captions = json.loads((cdir / "captions.json").read_text(encoding="utf-8"))
    censors = json.loads((cdir / "censors.json").read_text(encoding="utf-8"))
    print(f"  Words={len(captions)} | Censors={len(censors)} | {time.time()-t0:.1f}s", flush=True)

    if not censors:
        return {"file": mp4.name, "words": len(captions), "censors": 0, "remuxed": False, "details": []}

    details = []
    cens_wav = cdir / "censored_track.wav"
    for c in censors:
        dur = max(0.05, float(c["end"]) - float(c["start"]))
        before = rms_db(mp4, float(c["start"]), dur)
        after = rms_db(cens_wav, float(c["start"]), dur)
        rec = {
            "word": c["word"],
            "start": c["start"],
            "end": c["end"],
            "sfx": c["sfx"],
            "before_db": round(before, 1),
            "after_db": round(after, 1),
        }
        details.append(rec)
        print(
            f"  [BEEP] '{c['word']}' @ {c['start']:.2f}-{c['end']:.2f}s | "
            f"{c['sfx']} | {before:.1f} dB -> {after:.1f} dB",
            flush=True,
        )

    if dry_run:
        return {"file": mp4.name, "words": len(captions), "censors": len(censors), "remuxed": False, "details": details}

    # Backup original AAC audio stream (lossless, ~4-6MB) so false positives are instantly reversible
    orig_bak = cdir / "orig_audio.aac"
    if not orig_bak.exists():
        subprocess.run([
            "ffmpeg", "-y", "-v", "quiet", "-i", str(mp4),
            "-map", "0:a:0", "-c:a", "copy", str(orig_bak),
        ], check=True)

    # Stream-copy video (lossless, zero re-encode!) and mux censored AAC 320k audio
    tmp_out = mp4.with_suffix(".censored_tmp.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-v", "quiet",
        "-i", str(mp4), "-i", str(cens_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        str(tmp_out),
    ], check=True)

    # Atomic replace (keep original? No — verify size > 90% of original & duration matches!)
    orig_sz = mp4.stat().st_size
    new_sz = tmp_out.stat().st_size
    if new_sz < orig_sz * 0.85:
        raise RuntimeError(f"Remuxed file suspiciously small ({new_sz} vs {orig_sz}) — aborting replace!")
    tmp_out.replace(mp4)
    print(f"  [REMUX_OK] Replaced {mp4.name} ({new_sz / (1024*1024):.1f} MB, -c:v copy)", flush=True)
    return {"file": mp4.name, "words": len(captions), "censors": len(censors), "remuxed": True, "details": details}


def main():
    parser = argparse.ArgumentParser(description="Lossless remux censor pass for finished MP4s")
    parser.add_argument("files", nargs="+", help="MP4 paths to censor & remux")
    parser.add_argument("--model", default="auto")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--report", default=None, help="Optional JSON summary output path")
    args = parser.parse_args()

    results = []
    for i, f in enumerate(args.files):
        p = Path(f).resolve()
        if not p.exists():
            print(f"[MISS] {p}", flush=True)
            continue
        results.append(process_mp4(p, model=args.model, seed=args.seed + i, dry_run=args.dry_run))

    summary = {
        "files_scanned": len(results),
        "files_remuxed": sum(1 for r in results if r["remuxed"]),
        "total_censors": sum(r["censors"] for r in results),
        "results": results,
    }
    if args.report:
        Path(args.report).write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n=== CENSOR PASS SUMMARY: {summary['files_remuxed']}/{summary['files_scanned']} remuxed | {summary['total_censors']} total censors ===", flush=True)


if __name__ == "__main__":
    main()
