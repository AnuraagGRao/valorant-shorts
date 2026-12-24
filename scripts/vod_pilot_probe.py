r"""
K-Crew (formerly VAI-Crew) Competitive VOD Pilot Probe (Kei OS // RadiCalzMad)
Zero-bloat YouTube stream scanner:
  1. Fetches metadata (description, date, duration, game) for the N newest streams
     — catches 2026 "RadiCalzMad be streaming Nth" VODs whose titles omit "VALORANT".
  2. Downloads compact storyboard sprite sheets (<< 2 MB) for a single Canary VOD
     so we can map match boundaries (Comp vs non-comp / queue / breaks) with ZERO
     multi-GB video download.
  3. Optionally pulls a tiny 30s 1080p slice via --download-sections to confirm
     clean targeted extraction for future match recap / Eggwick v2 Shorts mining.
"""

import argparse
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

PROJ = Path(r"z:\Coding\Weekend Stuff\valorant-shorts")
YT_DLP = PROJ / ".venv" / "Scripts" / "yt-dlp.exe"
OUT_DIR = Path(r"Y:\valorant-work\vod_pilot")
OUT_DIR.mkdir(parents=True, exist_ok=True)

COMP_RX = re.compile(
    r"\b(valorant|valo|ranked|rank grind|comp|competitive|the finals|cs2|csgo|apex legends|rocket league|marvel rivals|overwatch)\b",
    re.I,
)
NON_COMP_RX = re.compile(
    r"\b(deathmatch|minecraft|elden ring|sekiro|gta|palworld|re:zero|anime|coding|horror|phasmophobia|lethal company|roblox|just chatting|watch party)\b",
    re.I,
)


def classify_stream(title: str, desc: str) -> str:
    # Prefer line-1 "Playing - <Game>" when present so boilerplate footers never cause false positives
    first_line = next((ln.strip() for ln in (desc or "").splitlines() if ln.strip()), "")
    m_play = re.match(r"^playing\s*[-:]\s*(.+)$", first_line, re.I)
    if m_play:
        game = m_play.group(1).strip()
        mc = COMP_RX.search(game)
        if mc:
            return f"COMP:{mc.group(1).lower()}"
        return f"SKIP:{game[:24].lower()}"
    # Fallback to title only (never boilerplate footer)
    mc = COMP_RX.search(title or "")
    if mc:
        return f"COMP:{mc.group(1).lower()}"
    mn = NON_COMP_RX.search(title or "")
    if mn:
        return f"SKIP:{mn.group(1).lower()}"
    return "UNKNOWN"


def fetch_meta(vid: str) -> dict:
    cache = OUT_DIR / f"meta_{vid}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    r = subprocess.run(
        [str(YT_DLP), "--dump-json", "--no-warnings", f"https://www.youtube.com/watch?v={vid}"],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(r.stdout)
    slim = {
        "id": data.get("id"),
        "title": data.get("title"),
        "upload_date": data.get("upload_date"),
        "duration": data.get("duration"),
        "view_count": data.get("view_count"),
        "description": data.get("description") or "",
        "storyboards": [
            {
                "format_id": f.get("format_id"),
                "width": f.get("width"),
                "height": f.get("height"),
                "rows": f.get("rows"),
                "columns": f.get("columns"),
                "fps": f.get("fps"),
                "fragments": f.get("fragments") or [],
            }
            for f in data.get("formats") or []
            if f.get("format_note") == "storyboard" or f.get("ext") == "mhtml"
        ],
    }
    cache.write_text(json.dumps(slim, indent=2, ensure_ascii=False), encoding="utf-8")
    return slim


def probe_recent(limit: int = 12) -> list[dict]:
    raw_lines = (OUT_DIR / "streams_raw.jsonl").read_text(encoding="utf-8", errors="replace").splitlines()
    items = [json.loads(ln) for ln in raw_lines if ln.strip()][:limit]
    results = []
    print(f"\n=== PROBING {len(items)} NEWEST STREAMS (METADATA ONLY) ===")
    for it in items:
        vid = it["id"]
        try:
            m = fetch_meta(vid)
        except Exception as e:
            print(f"  [ERR] {vid}: {e}")
            continue
        cls = classify_stream(m["title"] or "", m["description"] or "")
        dur_m = (m.get("duration") or 0) / 60.0
        first_line = (m["description"] or "").splitlines()[0][:55] if m["description"] else ""
        print(f"  {cls:<18} | {m.get('upload_date')} | {vid} | {dur_m:5.1f}m | {m['title'][:36]:<36} | {first_line}")
        results.append({**{k: m[k] for k in ("id", "title", "upload_date", "duration", "view_count")}, "class": cls, "desc_head": first_line})
    out_p = OUT_DIR / "recent_streams_classified.json"
    out_p.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[SAVED] {out_p}")
    return results


def fetch_storyboard_sheets(vid: str, max_sheets: int = 4) -> list[Path]:
    meta = fetch_meta(vid)
    sbs = sorted(meta.get("storyboards") or [], key=lambda x: (x.get("width") or 0) * (x.get("height") or 0), reverse=True)
    if not sbs:
        print(f"[WARN] No storyboards found for {vid}")
        return []
    best = sbs[0]
    frags = best.get("fragments") or []
    sb_dir = OUT_DIR / f"sb_{vid}"
    sb_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    # Pick evenly spaced sheets across the entire stream to map games/matches cheaply
    idxs = [round(i * (len(frags) - 1) / max(1, min(max_sheets, len(frags)) - 1)) for i in range(min(max_sheets, len(frags)))]
    idxs = sorted(set(idxs))
    for i in idxs:
        url = frags[i]["url"]
        out_p = sb_dir / f"sheet_{i:02d}_t{int(frags[i].get('duration', 0))}s.jpg"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            out_p.write_bytes(resp.read())
        saved.append(out_p)
        print(f"  [SB] {out_p.name} ({out_p.stat().st_size // 1024} KB)")
    print(f"[SB_OK] {vid}: {len(saved)}/{len(frags)} sheets ({best.get('width')}x{best.get('height')}, {best.get('rows')}x{best.get('columns')} grid)")
    return saved


def test_slice(vid: str, start: str = "00:30:00", end: str = "00:30:30") -> Path:
    out_mp4 = OUT_DIR / f"canary_{vid}_30s.mp4"
    if out_mp4.exists():
        out_mp4.unlink()
    cmd = [
        str(YT_DLP),
        "--no-warnings",
        "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/best",
        "--download-sections", f"*{start}-{end}",
        "--force-keyframes-at-cuts",
        "-o", str(out_mp4),
        f"https://www.youtube.com/watch?v={vid}",
    ]
    print(f"\n[SLICE] Pulling {start}-{end} from {vid}...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not out_mp4.exists():
        print(f"[SLICE_ERR] rc={r.returncode} stderr={r.stderr[-600:]}")
        sys.exit(1)
    mb = out_mp4.stat().st_size / 1048576
    print(f"[SLICE_OK] {out_mp4.name} | {mb:.2f} MB")
    return out_mp4


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--probe-recent", type=int, default=12)
    p.add_argument("--canary", type=str, default="gqNEKiN-wSw")
    p.add_argument("--sb-sheets", type=int, default=4)
    p.add_argument("--skip-slice", action="store_true")
    args = p.parse_args()

    if args.probe_recent > 0:
        probe_recent(args.probe_recent)
    if args.canary:
        fetch_storyboard_sheets(args.canary, max_sheets=args.sb_sheets)
        if not args.skip_slice:
            test_slice(args.canary)


if __name__ == "__main__":
    main()
