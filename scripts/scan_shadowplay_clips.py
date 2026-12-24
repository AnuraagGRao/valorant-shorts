import json
import subprocess
import wave
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

CLIPS = [
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.12.15 - 22.29.17.04.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.12.08 - 23.26.33.02.DVR.mp4"),
    Path(r"C:\Users\anura\Videos\NVIDIA\Valorant\Valorant 2026.12.08 - 01.16.59.02.DVR.mp4"),
]

OUT_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\ew_scan")
OUT_DIR.mkdir(parents=True, exist_ok=True)

model = WhisperModel("small", device="cpu", compute_type="int8")
report = []

for clip in CLIPS:
    if not clip.exists():
        continue
    wav_path = OUT_DIR / f"{clip.stem}.wav"
    if not wav_path.exists():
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

    # 1-second RMS energy profile for fight/loudness spikes
    hop = sr
    n_secs = len(audio) // hop
    rms = [float(np.sqrt(np.mean(audio[i * hop : (i + 1) * hop] ** 2))) for i in range(n_secs)]
    top_peaks = sorted([(i, round(v, 4)) for i, v in enumerate(rms)], key=lambda x: x[1], reverse=True)[:12]

    segments, _ = model.transcribe(audio, beam_size=3, vad_filter=True, word_timestamps=True)
    transcript = []
    for seg in segments:
        words = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in (seg.words or [])]
        transcript.append({
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text.strip(),
            "words": words,
        })

    entry = {
        "clip": str(clip),
        "name": clip.name,
        "duration_sec": round(len(audio) / sr, 2),
        "top_energy_secs": top_peaks,
        "transcript": transcript,
    }
    report.append(entry)
    print(f"=== {clip.name} ({entry['duration_sec']}s) | segments={len(transcript)} ===", flush=True)
    for t in transcript[:15]:
        print(f"  [{t['start']:6.1f} - {t['end']:6.1f}] {t['text']}", flush=True)

(OUT_DIR / "shadowplay_scan_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print("DONE_SCAN", flush=True)
