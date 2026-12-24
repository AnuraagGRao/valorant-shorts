import json
import wave
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

SCAN_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_archive")
OUT = SCAN_DIR / "ace_1s" / "ace_transcripts.json"
OUT.parent.mkdir(parents=True, exist_ok=True)

ACES = [
    ("a1_jun02_corrode_dragon", "Valorant 2026.06.02 - 16.32.23.02.DVR.mp4", 275, 298),
    ("a2_jun22_abyss_empress", "Valorant 2026.06.22 - 22.50.22.03.DVR.mp4", 244, 289),
    ("a3_may29_lotus_empress", "Valorant 2026.05.29 - 20.10.24.02.DVR.mp4", 258, 297),
    ("a4_may02_ascent_neon", "Valorant 2026.05.02 - 18.22.40.04.DVR.mp4", 205, 261),
    ("a5_apr24_1828_split_phantom", "Valorant 2026.04.24 - 18.28.33.07.DVR.mp4", 263, 297),
    ("a6_apr24_1809_split_sheriff", "Valorant 2026.04.24 - 18.09.30.06.DVR.mp4", 258, 287),
]

model = WhisperModel("small", device="cpu", compute_type="int8")
transcripts = {}
for tag, fname, t0, t1 in ACES:
    wav_p = SCAN_DIR / fname.replace(".mp4", ".wav")
    if not wav_p.exists():
        continue
    with wave.open(str(wav_p), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    sub = audio[int(max(0, t0 - 3) * sr) : int((t1 + 4) * sr)]
    segs, _ = model.transcribe(sub, beam_size=3, vad_filter=True, task="translate")
    lines = []
    for s in segs:
        lines.append({
            "start": round(max(0, t0 - 3) + s.start, 2),
            "end": round(max(0, t0 - 3) + s.end, 2),
            "text": s.text.strip(),
        })
    transcripts[tag] = lines
    print(f"=== {tag} ===", flush=True)
    for l in lines:
        print(f"  [{l['start']:6.2f}-{l['end']:6.2f}] {l['text']}", flush=True)

OUT.write_text(json.dumps(transcripts, indent=2), encoding="utf-8")
print("DONE_WHISPER_6", flush=True)
