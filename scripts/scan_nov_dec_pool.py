import json
import subprocess
import time
import wave
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

CLIPS = [
    # Dec 2026 (mine unused rounds!)
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.12.15 - 22.29.17.04.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.12.08 - 23.26.33.02.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.12.08 - 01.16.59.02.DVR.mp4"),
    # Untouched Nov 2026 (11 clips)
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.30 - 16.04.49.02.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.28 - 16.12.06.04.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.28 - 15.45.27.03.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.28 - 15.03.54.02.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.25 - 16.34.19.02.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.25 - 04.42.01.03.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.25 - 04.28.19.02.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.13 - 18.03.57.03.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.11 - 02.06.24.05.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.07 - 13.42.40.02.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.11.07 - 00.21.01.04.DVR.mp4"),
]

OUT_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_nov_dec")
OUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_PATH = OUT_DIR / "scan_report.json"

def find_energy_clusters(rms: list[float], window_sec: int = 25, top_k: int = 4) -> list[dict]:
    """Find top non-overlapping high-energy windows (e.g. fights/clutches/screams)."""
    n = len(rms)
    if n == 0:
        return []
    # Smooth with 5s moving average to find sustained fights rather than single mic pops
    arr = np.array(rms, dtype=np.float32)
    kernel = np.ones(5, dtype=np.float32) / 5.0
    smooth = np.convolve(arr, kernel, mode="same")
    order = np.argsort(smooth)[::-1]
    clusters = []
    used = np.zeros(n, dtype=bool)
    for idx in order:
        if used[idx]:
            continue
        start = max(0, int(idx) - window_sec + 6)
        end = min(n, int(idx) + 8)
        used[max(0, start - 10) : min(n, end + 10)] = True
        clusters.append({
            "peak_sec": int(idx),
            "start_sec": start,
            "end_sec": end,
            "peak_rms": round(float(arr[idx]), 4),
            "smooth_rms": round(float(smooth[idx]), 4),
        })
        if len(clusters) >= top_k:
            break
    clusters.sort(key=lambda c: c["start_sec"])
    return clusters

def main():
    t_start = time.time()
    print("[*] Loading Whisper small (int8, CPU)...", flush=True)
    model = WhisperModel("small", device="cpu", compute_type="int8")

    # Also reuse cached WAVs from ew_scan if present
    ew_scan_dir = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\ew_scan")
    report = []

    for idx, clip in enumerate(CLIPS, 1):
        if not clip.exists():
            print(f"[!] Missing: {clip}", flush=True)
            continue
        t0 = time.time()
        wav_path = OUT_DIR / f"{clip.stem}.wav"
        ew_wav = ew_scan_dir / f"{clip.stem}.wav"
        if not wav_path.exists() and ew_wav.exists():
            wav_path = ew_wav
        elif not wav_path.exists():
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(clip), "-vn", "-ac", "1", "-ar", "16000", str(wav_path)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )

        with wave.open(str(wav_path), "rb") as wf:
            sr = wf.getframerate()
            raw = wf.readframes(wf.getnframes())
        audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        dur = round(len(audio) / sr, 2)

        hop = sr
        n_secs = len(audio) // hop
        rms = [float(np.sqrt(np.mean(audio[i * hop : (i + 1) * hop] ** 2))) for i in range(n_secs)]
        clusters = find_energy_clusters(rms, window_sec=28, top_k=4)

        segments, info = model.transcribe(
            audio,
            beam_size=2,
            vad_filter=True,
            task="translate",
            word_timestamps=False,
        )
        transcript = []
        for seg in segments:
            txt = seg.text.strip()
            if txt:
                transcript.append({
                    "start": round(seg.start, 2),
                    "end": round(seg.end, 2),
                    "text": txt,
                })

        entry = {
            "clip": str(clip),
            "name": clip.name,
            "duration_sec": dur,
            "clusters": clusters,
            "transcript": transcript,
        }
        report.append(entry)
        REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(
            f"[{idx}/{len(CLIPS)}] {clip.name} ({dur}s) | {time.time()-t0:.1f}s | "
            f"clusters={[c['peak_sec'] for c in clusters]} | segs={len(transcript)}",
            flush=True,
        )

    print(f"DONE_ALL in {time.time()-t_start:.1f}s -> {REPORT_PATH}", flush=True)

if __name__ == "__main__":
    main()
