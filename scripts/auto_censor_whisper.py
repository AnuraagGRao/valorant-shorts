"""
Local Swear Auto-Censor & Word-Level Karaoke Caption Engine (Kei OS // RadiCalzMad)
Runs faster-whisper locally ($0 cost) on either:
  - Outplayed isolated Mic track (--track 2) -> surgical mute ONLY on Mic, Game untouched!
  - Mixed audio / Stream VODs (--track 0)     -> short soft duck + rotated mute SFX overlay.

Rotates Radi's 4 locked soft-mute WAVs (never repeats back-to-back):
  mute_01_tape_dip.wav, mute_03_mic_switch.wav, mute_04_velvet_tick.wav, mute_05_sub_thump.wav
"""

import argparse
import json
import os
import random
import re
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np


def _register_nvidia_cuda_dlls() -> None:
    """Register pip-installed nvidia-cublas-cu12 / nvidia-cudnn-cu12 DLL dirs on Windows."""
    if os.name != "nt":
        return
    site_pkgs = Path(sys.prefix) / "Lib" / "site-packages" / "nvidia"
    if not site_pkgs.exists():
        return
    for bin_dir in site_pkgs.glob("*/bin"):
        if bin_dir.is_dir():
            s = str(bin_dir)
            if s not in os.environ.get("PATH", ""):
                os.environ["PATH"] = s + os.pathsep + os.environ.get("PATH", "")
            try:
                os.add_dll_directory(s)
            except (AttributeError, OSError):
                pass


_register_nvidia_cuda_dlls()

PROJECT_DIR = Path(__file__).resolve().parent.parent
SFX_DIR = PROJECT_DIR / "public" / "ew_sfx"
CONFIG_PATH = Path(__file__).resolve().parent / "censor_config.json"


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def normalize_word(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def is_profane_token(
    raw_txt: str,
    blocklist: set[str],
    hi_subs: tuple[str, ...] = (),
    ur_subs: tuple[str, ...] = (),
    regexes: tuple[re.Pattern, ...] = (),
) -> bool:
    stripped = raw_txt.strip()
    norm = normalize_word(stripped)
    if norm and norm in blocklist:
        return True
    if norm and regexes and any(rx.match(norm) for rx in regexes):
        return True
    # Check Devanagari/Urdu/non-ASCII exact matches & stem substrings
    low = stripped.lower().strip("।,!?.\"'()-؟،؛")
    if low in blocklist:
        return True
    if hi_subs and any(sub in low for sub in hi_subs):
        return True
    if ur_subs and any(sub in low for sub in ur_subs):
        return True
    # Whisper sometimes emits pre-masked profanity like "f**k!" or "s**t"
    core = re.sub(r"^[^a-z0-9*]+|[^a-z0-9*]+$", "", stripped.lower())
    if "*" in core and re.search(r"[a-z0-9]", core):
        pattern = re.escape(core).replace(r"\*", "[a-z0-9]+")
        if any(re.fullmatch(pattern, bw) for bw in blocklist):
            return True
        if re.fullmatch(r"[a-z]+\*+[a-z]+", core):
            return True
    return False


def merge_censor_windows(windows: list[dict], gap_sec: float = 0.15) -> list[dict]:
    if not windows:
        return []
    ordered = sorted(windows, key=lambda c: (c["start"], c["end"]))
    merged = [dict(ordered[0])]
    for cur in ordered[1:]:
        prev = merged[-1]
        if cur["start"] <= prev["end"] + gap_sec:
            prev["end"] = max(prev["end"], cur["end"])
            if cur["word"] not in prev["word"]:
                prev["word"] = f"{prev['word']} + {cur['word']}"
        else:
            merged.append(dict(cur))
    return merged


def mask_word(w: str) -> str:
    stripped = w.strip()
    if len(stripped) <= 1:
        return "*"
    if len(stripped) == 2:
        return stripped[0] + "*"
    return stripped[0] + "*" * (len(stripped) - 2) + stripped[-1]


HALLUCINATION_PHRASES = (
    "thanks for watching",
    "thank you for watching",
    "thank you so much for watching",
    "see you in the next video",
    "see you guys in the next video",
    "see you next time",
    "see you in the next one",
    "subscribe to my channel",
    "please subscribe",
    "like and subscribe",
    "subtitles by",
    "transcribed by",
    "amara org",
    "captioning by",
)


def filter_hallucinated_captions(captions: list[dict]) -> tuple[list[dict], int]:
    """
    Removes classic silent-mic Whisper hallucinations & n-gram repetition loops
    from display captions ONLY (run AFTER censor window detection so no swear
    can ever be skipped).
    """
    if not captions:
        return [], 0

    def norm_tok(s: str) -> str:
        return normalize_word(s)

    n = len(captions)
    drop = [False] * n
    norm_words = [norm_tok(c["word"]) for c in captions]

    # 1. Exact YouTube-subtitle phantom phrases
    joined_spans = []
    # Check any window up to 9 words against HALLUCINATION_PHRASES
    for i in range(n):
        if drop[i]:
            continue
        for wlen in range(2, min(10, n - i + 1)):
            phrase = " ".join(tok for tok in norm_words[i : i + wlen] if tok)
            if not phrase:
                continue
            # Also ignore optional leading "ill" / "well" / "so" / "guys"
            for hp in HALLUCINATION_PHRASES:
                if phrase == hp or phrase == f"ill {hp}" or phrase == f"we {hp}":
                    # Keep any word explicitly flagged censored just in case
                    if not any(captions[k].get("censored") for k in range(i, i + wlen)):
                        for k in range(i, i + wlen):
                            drop[k] = True
                        joined_spans.append(phrase)
                    break

    # 2. Collapse consecutive n-gram repetition loops (keep 1st occurrence, drop 2nd+ repeats)
    # e.g. "a little bit of a little bit of a little" or "give me 2 on v1" x4
    for pat_len in (1, 2, 3, 4, 5):
        i = 0
        while i + pat_len * 3 <= n:
            if any(drop[k] for k in range(i, i + pat_len)):
                i += 1
                continue
            pat = norm_words[i : i + pat_len]
            if not any(pat):
                i += 1
                continue
            # Skip short natural hype calls like "nice nice nice" (only collapse if pat_len>=2 or >=4 repeats)
            min_reps = 4 if pat_len == 1 else 3
            reps = 1
            while i + (reps + 1) * pat_len <= n:
                nxt = norm_words[i + reps * pat_len : i + (reps + 1) * pat_len]
                if nxt == pat:
                    reps += 1
                else:
                    break
            if reps >= min_reps:
                # Keep the first occurrence, drop the runaway loop tail
                for k in range(i + pat_len, i + reps * pat_len):
                    if not captions[k].get("censored"):
                        drop[k] = True
                i += reps * pat_len
            else:
                i += 1

    # Also drop orphan trailing prefix of a dropped loop (e.g. final "of a little")
    kept = [c for idx, c in enumerate(captions) if not drop[idx]]
    dropped_cnt = n - len(kept)
    return kept, dropped_cnt


def load_wav_mono_f32(path: Path, target_sr: int = 48000) -> np.ndarray:
    tmp = path
    if path.suffix.lower() != ".wav":
        raise ValueError(f"Expected WAV file, got {path}")
    with wave.open(str(tmp), "rb") as wf:
        sr = wf.getframerate()
        n_ch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if n_ch > 1:
        arr = arr.reshape(-1, n_ch).mean(axis=1)
    if sr != target_sr:
        # Simple linear resample for short SFX WAVs
        new_len = max(1, int(round(len(arr) * target_sr / sr)))
        arr = np.interp(np.linspace(0, len(arr) - 1, new_len), np.arange(len(arr)), arr).astype(np.float32)
    return arr


def extract_track_wav(media_path: Path, track_idx: int, out_wav: Path, sr: int = 48000, channels: int = 2) -> None:
    cmd = [
        "ffmpeg", "-y", "-v", "quiet", "-i", str(media_path),
        "-map", f"0:a:{track_idx}", "-ar", str(sr), "-ac", str(channels), "-c:a", "pcm_s16le",
        str(out_wav),
    ]
    res = subprocess.run(cmd)
    if res.returncode != 0:
        raise RuntimeError(f"Failed extracting audio track 0:a:{track_idx} from {media_path}")


def pick_rotated_sfx(pool: list[str], prev: str | None, rng: random.Random) -> str:
    choices = [s for s in pool if s != prev] or pool
    return rng.choice(choices)


def apply_censors_to_wav(src_wav: Path, censors: list[dict], out_wav: Path, duck_db: float = -80.0) -> None:
    """Mutes (or deeply ducks) censor windows on src_wav and overlays rotated soft-mute SFX."""
    with wave.open(str(src_wav), "rb") as wf:
        sr = wf.getframerate()
        n_ch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if n_ch > 1:
        audio = audio.reshape(-1, n_ch)
    else:
        audio = audio.reshape(-1, 1)

    gain = 0.0 if duck_db <= -60.0 else float(10.0 ** (duck_db / 20.0))
    fade_n = max(1, int(sr * 0.012))  # 12ms anti-click fade

    sfx_cache: dict[str, np.ndarray] = {}
    for c in censors:
        s_idx = max(0, int(round(c["start"] * sr)))
        e_idx = min(len(audio), int(round(c["end"] * sr)))
        if e_idx <= s_idx:
            continue
        # Smooth duck envelope inside window
        env = np.full((e_idx - s_idx, 1), gain, dtype=np.float32)
        fn = min(fade_n, len(env) // 2)
        if fn > 0:
            env[:fn, 0] = np.linspace(1.0, gain, fn, dtype=np.float32)
            env[-fn:, 0] = np.linspace(gain, 1.0, fn, dtype=np.float32)
        audio[s_idx:e_idx] *= env

        # Overlay rotated SFX (trim/pad at window start & end)
        sfx_name = c["sfx"]
        if sfx_name not in sfx_cache:
            sfx_path = SFX_DIR / sfx_name
            sfx_cache[sfx_name] = load_wav_mono_f32(sfx_path, target_sr=sr)
        sfx = sfx_cache[sfx_name]
        wlen = e_idx - s_idx
        if len(sfx) <= wlen:
            placed = sfx
        else:
            # Keep crisp onset + crisp release matching exact word duration
            half_head = wlen // 2
            half_tail = wlen - half_head
            placed = np.concatenate([sfx[:half_head], sfx[-half_tail:]])
        audio[s_idx : s_idx + len(placed)] += placed[:, None]

    np.clip(audio, -0.98, 0.98, out=audio)
    pcm = (audio * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(n_ch)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main():
    parser = argparse.ArgumentParser(description="Local Whisper auto-censor + word-level captions")
    parser.add_argument("input", type=str, help="Input MP4 or WAV file")
    parser.add_argument("--track", type=int, default=2, help="Audio track index (Outplayed: 2=Mic, 1=Game, 0=Desktop)")
    parser.add_argument("--mixed", action="store_true", help="Treat track as mixed audio (ducks instead of hard mute)")
    parser.add_argument("--model", type=str, default="auto", help="Whisper model size or 'auto' (large-v3-turbo on CUDA, small on CPU)")
    parser.add_argument("--device", type=str, default="auto", help="auto (CUDA if working, else CPU), cuda, or cpu")
    parser.add_argument("--language", type=str, default=None, help="Optional language code (e.g. en, hi)")
    parser.add_argument("--hinglish", action="store_true", help="Run dual EN+HI pass with vad_filter=False for Hinglish streams")
    parser.add_argument("--no-vad", action="store_true", help="Disable Silero VAD so loud gunshots never hide swears")
    parser.add_argument("--out-dir", type=str, default=None, help="Output directory for JSON/WAV artifacts")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--skip-render-audio", action="store_true")
    parser.add_argument("--print-transcript", action="store_true", help="Print full raw EN/HI transcripts for audit")
    args = parser.parse_args()

    from faster_whisper import WhisperModel
    import ctranslate2

    cfg = load_config()
    media = Path(args.input).resolve()
    out_dir = Path(args.out_dir).resolve() if args.out_dir else media.parent / f"{media.stem}_censor"
    out_dir.mkdir(parents=True, exist_ok=True)

    is_wav = media.suffix.lower() == ".wav"
    whisper_wav = out_dir / "src_track_16k.wav"
    full_wav = media if is_wav else out_dir / "src_track_48k.wav"

    if is_wav:
        subprocess.run(["ffmpeg", "-y", "-v", "quiet", "-i", str(media), "-ar", "16000", "-ac", "1", str(whisper_wav)], check=True)
    else:
        extract_track_wav(media, args.track, whisper_wav, sr=16000, channels=1)
        if not args.skip_render_audio:
            extract_track_wav(media, args.track, full_wav, sr=48000, channels=2)

    # Smart CUDA detection with graceful CPU fallback
    cuda_ok = False
    if args.device in ("auto", "cuda"):
        try:
            cuda_types = ctranslate2.get_supported_compute_types("cuda")
            cuda_ok = bool(cuda_types)
        except Exception:
            cuda_ok = False

    req_model = args.model or "auto"
    if req_model == "auto":
        model_name = cfg.get("default_whisper_model", "large-v3-turbo") if cuda_ok else cfg.get("fallback_cpu_model", "small")
    else:
        model_name = req_model

    device_used = "cuda" if cuda_ok and args.device != "cpu" else "cpu"
    compute_type = "float16" if device_used == "cuda" else "int8"

    use_vad = False  # Default OFF: Silero VAD eats swears under gunshots & overlapping VOIP!
    # Feed float32 PCM directly to bypass PyAV 19's removed metadata_errors kwarg
    audio_16k = load_wav_mono_f32(whisper_wav, target_sr=16000)

    def _load_model(m_name: str, dev: str, ctype: str):
        print(f"[Whisper] Loading '{m_name}' on {dev} ({ctype}, vad={use_vad}, hinglish={args.hinglish})...", flush=True)
        return WhisperModel(m_name, device=dev, compute_type=ctype)

    try:
        model = _load_model(model_name, device_used, compute_type)
    except Exception as e:
        if device_used == "cuda":
            print(f"[Whisper_WARN] CUDA init failed ({e}); falling back to CPU small (int8).", flush=True)
            device_used = "cpu"
            compute_type = "int8"
            model_name = cfg.get("fallback_cpu_model", "small")
            model = _load_model(model_name, device_used, compute_type)
        else:
            raise

    blocklist = {normalize_word(w) for w in cfg.get("blocklist_words", []) if normalize_word(w)}
    blocklist |= {w.strip().lower() for w in cfg.get("blocklist_words", []) if w.strip()}
    hi_subs = tuple(cfg.get("blocklist_substrings_hi", []))
    ur_subs = tuple(cfg.get("blocklist_substrings_ur", []))
    rx_list = tuple(re.compile(p) for p in cfg.get("blocklist_regexes", []))
    phrase_set = {
        tuple((normalize_word(tok) or tok.strip().lower()) for tok in ph)
        for ph in cfg.get("blocklist_phrases", [])
        if len(ph) >= 2
    }
    max_phrase_len = max((len(p) for p in phrase_set), default=2)
    pad_before = float(cfg.get("pad_before_sec", 0.14))
    pad_after = float(cfg.get("pad_after_sec", 0.22))
    prompt_en = cfg.get("initial_prompt_en")
    prompt_hi = cfg.get("initial_prompt_hi")
    pool = list(cfg["sfx_pool"])
    rng = random.Random(args.seed)

    def scan_pass(lang: str | None) -> tuple[list[dict], list[dict], str, str]:
        iprompt = prompt_hi if lang == "hi" else prompt_en
        segs, inf = model.transcribe(
            audio_16k,
            word_timestamps=True,
            vad_filter=use_vad,
            condition_on_previous_text=False,
            no_speech_threshold=0.35,
            log_prob_threshold=-1.5,
            beam_size=5,
            initial_prompt=iprompt,
            language=lang,
        )
        raw_words = [w for seg in segs for w in (seg.words or [])]
        raw_text = " ".join(w.word.strip() for w in raw_words if w.word.strip())
        caps: list[dict] = []
        wins: list[dict] = []
        i = 0
        while i < len(raw_words):
            matched_len = 0
            for plen in range(min(max_phrase_len, len(raw_words) - i), 1, -1):
                tup = tuple((normalize_word(raw_words[i + j].word.strip()) or raw_words[i + j].word.strip().lower().strip("।,!?.\"'()-؟،؛")) for j in range(plen))
                if tup in phrase_set:
                    matched_len = plen
                    break
            if matched_len:
                span = raw_words[i : i + matched_len]
                wins.append({
                    "word": " ".join(w.word.strip() for w in span),
                    "start": round(max(0.0, float(span[0].start) - pad_before), 3),
                    "end": round(float(span[-1].end) + pad_after, 3),
                })
                for w in span:
                    caps.append({
                        "word": mask_word(w.word.strip()),
                        "start": round(float(w.start), 3),
                        "end": round(float(w.end), 3),
                        "censored": True,
                    })
                i += matched_len
                continue
            w = raw_words[i]
            raw_txt = w.word.strip()
            is_bad = is_profane_token(raw_txt, blocklist, hi_subs, ur_subs, rx_list)
            if is_bad:
                wins.append({
                    "word": raw_txt,
                    "start": round(max(0.0, float(w.start) - pad_before), 3),
                    "end": round(float(w.end) + pad_after, 3),
                })
            caps.append({
                "word": mask_word(raw_txt) if is_bad else raw_txt,
                "start": round(float(w.start), 3),
                "end": round(float(w.end), 3),
                "censored": is_bad,
            })
            i += 1
        return caps, wins, inf.language, raw_text

    transcripts: dict[str, str] = {}
    if args.hinglish:
        captions, wins_en, lang_out, txt_en = scan_pass("en")
        _, wins_hi, _, txt_hi = scan_pass("hi")
        transcripts["en"] = txt_en
        transcripts["hi"] = txt_hi
        raw_censors = merge_censor_windows(wins_en + wins_hi)
        # Also mark EN caption words that fall inside a HI-detected censor window
        for cap in captions:
            mid = 0.5 * (cap["start"] + cap["end"])
            if not cap["censored"] and any(c["start"] <= mid <= c["end"] for c in raw_censors):
                cap["word"] = mask_word(cap["word"])
                cap["censored"] = True
        lang_label = f"en+hi ({lang_out})"
    else:
        captions, wins_one, lang_label, txt_one = scan_pass(args.language)
        transcripts[args.language or "auto"] = txt_one
        raw_censors = merge_censor_windows(wins_one)

    prev_sfx = None
    censors = []
    for c in raw_censors:
        sfx = pick_rotated_sfx(pool, prev_sfx, rng)
        prev_sfx = sfx
        censors.append({**c, "sfx": sfx})

    # Clean phantom silent-mic hallucinations/loops from display captions ONLY (after censors locked!)
    captions, hall_dropped = filter_hallucinated_captions(captions)

    (out_dir / "captions.json").write_text(json.dumps(captions, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "censors.json").write_text(json.dumps(censors, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "transcripts.json").write_text(
        json.dumps({"model": model_name, "device": device_used, "track": args.track, "transcripts": transcripts}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    if args.print_transcript or censors:
        for lk, lv in transcripts.items():
            if lv:
                preview = lv if args.print_transcript or len(lv) <= 280 else lv[:280] + "..."
                print(f"  [TRANSCRIPT_{lk.upper()}] {preview}", flush=True)
    hall_note = f" | HallucDropped={hall_dropped}" if hall_dropped else ""
    print(f"[OK] Model={model_name}/{device_used} | Track={args.track} | Lang={lang_label} | Words={len(captions)} | Censors={len(censors)}{hall_note} -> {out_dir}", flush=True)

    if not args.skip_render_audio:
        duck_db = float(cfg.get("mixed_audio_duck_db", -45)) if args.mixed else -90.0
        out_wav = out_dir / "censored_track.wav"
        apply_censors_to_wav(full_wav, censors, out_wav, duck_db=duck_db)
        print(f"[OK] Rendered censored WAV ({'duck ' + str(duck_db) + 'dB' if args.mixed else 'hard mute'}) -> {out_wav}", flush=True)

    whisper_wav.unlink(missing_ok=True)
    if not is_wav:
        full_wav.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
