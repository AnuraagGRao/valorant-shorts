import json
import wave
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

SCAN_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_nov_dec")
OUT = SCAN_DIR / "precise_transcripts.json"

WINDOWS = [
    ("w1_nov07_0021_ace", "Valorant 2026.11.07 - 00.21.01.04.DVR.wav", 226, 278),
    ("w2_nov28_1612_goty_ace", "Valorant 2026.11.28 - 16.12.06.04.DVR.wav", 240, 299),
    ("w2b_nov28_1612_pain4k", "Valorant 2026.11.28 - 16.12.06.04.DVR.wav", 150, 195),
    ("w3_nov28_1503_pistol4k", "Valorant 2026.11.28 - 15.03.54.02.DVR.wav", 226, 272),
    ("w4_nov07_1342_empress", "Valorant 2026.11.07 - 13.42.40.02.DVR.wav", 220, 298),
    ("w5_nov30_1604_360", "Valorant 2026.11.30 - 16.04.49.02.DVR.wav", 254, 299),
    ("w6_nov25_0428_4k", "Valorant 2026.11.25 - 04.28.19.02.DVR.wav", 2, 42),
]

model = WhisperModel("small", device="cpu", compute_type="int8")
res = {}

for tag, wav_name, t0, t1 in WINDOWS:
    with wave.open(str(SCAN_DIR / wav_name), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    sub = audio[int(t0 * sr) : int(t1 * sr)]

    segs_en, _ = model.transcribe(sub, beam_size=3, vad_filter=True, task="translate", word_timestamps=True)
    lines = []
    for s in segs_en:
        lines.append({
            "start": round(t0 + s.start, 2),
            "end": round(t0 + s.end, 2),
            "text": s.text.strip(),
        })
    res[tag] = lines
    print(f"=== {tag} ({t0}-{t1}s) ===")
    for l in lines:
        print(f"  [{l['start']:6.2f} - {l['end']:6.2f}] {l['text']}")

OUT.write_text(json.dumps(res, indent=2), encoding="utf-8")
print("DONE_PRECISE_TRANSCRIPTS")
