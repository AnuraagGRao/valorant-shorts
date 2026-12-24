r"""
K-Crew Full-Stream Storyboard Scanner (Kei OS // RadiCalzMad)
Downloads ALL YouTube storyboard sprite sheets for a VOD (~7-8 MB for 4.7 hrs)
in parallel, splits them into timestamped tiles, detects menu/lobby/RR screens vs
in-match gameplay, and renders compact overview strips so we can map every match
boundary and highlight window with ZERO multi-GB video download.
"""

import argparse
import concurrent.futures
import json
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_ROOT = Path(r"Y:\valorant-work\vod_pilot")


def fmt_ts(sec: float) -> str:
    s = int(max(0, round(sec)))
    h, rem = divmod(s, 3600)
    m, ss = divmod(rem, 60)
    return f"{h}:{m:02d}:{ss:02d}"


def download_one(args: tuple[int, str, Path]) -> tuple[int, Path | None]:
    idx, url, out_p = args
    if out_p.exists() and out_p.stat().st_size > 1000:
        return idx, out_p
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            out_p.write_bytes(resp.read())
        return idx, out_p
    except Exception:
        return idx, None


def tile_features(arr: np.ndarray) -> dict:
    # Valorant lobby/RR/menu screens tend to have darker/redder/bluer palettes with
    # far lower mid-screen contrast than gameplay; minimap sits top-left (~x 0..17%, y 0..38%)
    h, w, _ = arr.shape
    mean_rgb = arr.mean(axis=(0, 1))
    std_all = float(arr.std())
    # Top-center round timer / scoreboard region (light white/grey strip)
    top_center = arr[int(h * 0.01) : int(h * 0.09), int(w * 0.38) : int(w * 0.62)]
    top_bright = float(top_center.mean())
    # Bottom HUD health/ammo region (bright white digits at bottom center)
    bot_mid = arr[int(h * 0.87) : int(h * 0.96), int(w * 0.25) : int(w * 0.75)]
    bot_luma = float(bot_mid.mean())
    # Red/blue dominance for Victory/Defeat/RR/lobby screens
    r, g, b = float(mean_rgb[0]), float(mean_rgb[1]), float(mean_rgb[2])
    # Starting-soon / Thank-you galaxy screens are heavily blue/purple
    is_purple_card = (b > r + 28 and b > g + 18 and std_all > 40)
    # In-game minimap exists in top-left with gray geometry (low saturation, medium brightness)
    mm = arr[int(h * 0.06) : int(h * 0.34), int(w * 0.02) : int(w * 0.14)]
    mm_std = float(mm.std())
    return {
        "red": round(r, 1),
        "grn": round(g, 1),
        "blu": round(b, 1),
        "std": round(std_all, 1),
        "top_bright": round(top_bright, 1),
        "bot_luma": round(bot_luma, 1),
        "mm_std": round(mm_std, 1),
        "is_purple_card": is_purple_card,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("vid", help="YouTube video ID (e.g. gqNEKiN-wSw)")
    p.add_argument("--workers", type=int, default=8)
    args = p.parse_args()

    meta_p = OUT_ROOT / f"meta_{args.vid}.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8"))
    sbs = sorted(meta["storyboards"], key=lambda x: (x.get("width") or 0) * (x.get("height") or 0), reverse=True)
    best = sbs[0]
    frags = best["fragments"]
    rows, cols = int(best["rows"]), int(best["columns"])
    sb_dir = OUT_ROOT / f"sb_full_{args.vid}"
    sb_dir.mkdir(parents=True, exist_ok=True)

    # 1. Parallel download all storyboard sheets
    jobs = [(i, f["url"], sb_dir / f"sheet_{i:03d}.jpg") for i, f in enumerate(frags)]
    sheet_paths: dict[int, Path] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        for idx, path in ex.map(download_one, jobs):
            if path:
                sheet_paths[idx] = path
    total_mb = sum(pp.stat().st_size for pp in sheet_paths.values()) / 1048576
    print(f"[SB_ALL] Downloaded {len(sheet_paths)}/{len(frags)} sheets ({total_mb:.2f} MB) -> {sb_dir}")

    # 2. Extract exact timestamp per tile & visual features
    tiles = []
    t_cursor = 0.0
    tw, th = int(best["width"]), int(best["height"])
    for i, f in enumerate(frags):
        dur = float(f.get("duration") or 0)
        pp = sheet_paths.get(i)
        if not pp:
            t_cursor += dur
            continue
        img = Image.open(pp).convert("RGB")
        iw, ih = img.size
        actual_cols = max(1, round(iw / tw))
        actual_rows = max(1, round(ih / th))
        n_expected = rows * cols
        dt = dur / max(1, n_expected)
        for r in range(actual_rows):
            for c in range(actual_cols):
                crop = img.crop((c * tw, r * th, (c + 1) * tw, (r + 1) * th))
                arr = np.asarray(crop, dtype=np.float32)
                # Trailing black padding cells on final sheet
                if arr.mean() < 3.0 and arr.std() < 2.0:
                    continue
                t_sec = t_cursor + (r * cols + c) * dt
                feats = tile_features(arr)
                tiles.append({
                    "sheet": i, "r": r, "c": c,
                    "t": round(t_sec, 1), "ts": fmt_ts(t_sec),
                    **feats,
                })
        t_cursor += dur

    # 3. Classify coarse timeline blocks (purple card / menu-RR / in-game)
    # Build 1 compact overview grid sampling every ~2.5 min (every 15th tile) + separate RR/transition strip
    def make_grid(selected: list[dict], out_path: Path, grid_cols: int = 8, thumb_w: int = 240, thumb_h: int = 135):
        if not selected:
            return
        grid_rows = (len(selected) + grid_cols - 1) // grid_cols
        canvas = Image.new("RGB", (grid_cols * thumb_w, grid_rows * thumb_h), (12, 12, 16))
        draw = ImageDraw.Draw(canvas)
        cache: dict[int, Image.Image] = {}
        for k, td in enumerate(selected):
            si = td["sheet"]
            if si not in cache:
                cache[si] = Image.open(sheet_paths[si]).convert("RGB")
            crop = cache[si].crop((td["c"] * tw, td["r"] * th, (td["c"] + 1) * tw, (td["r"] + 1) * th))
            crop = crop.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            gx, gy = (k % grid_cols) * thumb_w, (k // grid_cols) * thumb_h
            canvas.paste(crop, (gx, gy))
            # Compact timestamp badge
            draw.rectangle([gx + 2, gy + 2, gx + 68, gy + 18], fill=(0, 0, 0))
            draw.text((gx + 5, gy + 4), td["ts"], fill=(255, 230, 80))
        canvas.save(out_path, format="JPEG", quality=82, optimize=True)
        print(f"[GRID] {out_path.name} ({len(selected)} tiles, {out_path.stat().st_size // 1024} KB)")

    # Overview strip: 1 tile every ~3 minutes (~96 tiles -> 2 super readable 6x8 grids!)
    step = max(1, len(tiles) // 96)
    sampled = tiles[::step]
    half = (len(sampled) + 1) // 2
    make_grid(sampled[:half], OUT_ROOT / f"{args.vid}_overview_1.jpg", grid_cols=6)
    make_grid(sampled[half:], OUT_ROOT / f"{args.vid}_overview_2.jpg", grid_cols=6)

    # Candidate match-end / RR / lobby screens: darker/lower mm_std than normal gameplay, skip purple card
    non_game = [
        t for t in tiles
        if (not t["is_purple_card"]) and (t["mm_std"] < 26.0 or (t["red"] > t["grn"] + 14 and t["std"] < 55))
    ]
    # Deduplicate consecutive hits inside 60s window
    compact_ng = []
    for t in non_game:
        if not compact_ng or t["t"] - compact_ng[-1]["t"] >= 45.0:
            compact_ng.append(t)
    make_grid(compact_ng[:48], OUT_ROOT / f"{args.vid}_breaks_rr.jpg", grid_cols=6)

    # Save index JSON
    idx_p = OUT_ROOT / f"{args.vid}_tiles.json"
    idx_p.write_text(json.dumps({"vid": args.vid, "duration_s": meta["duration"], "tile_count": len(tiles), "tiles": tiles, "breaks_rr": compact_ng}, indent=2), encoding="utf-8")
    print(f"[DONE] {len(tiles)} tiles indexed | {len(compact_ng)} break/RR candidates -> {idx_p}")


if __name__ == "__main__":
    main()
