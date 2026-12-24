#!/usr/bin/env python3
"""
Kei Mascot Glass-HUD Thumbnail & Cutout Pipeline (RadiCalzMad // Valorant 16:9)

1. Removes flat studio grey backdrop (#DCE1E8) from canonical Kei portraits via
   border-seeded flood-fill + anti-aliased edge feathering + spill suppression.
2. Extracts the sharpest mid-match 16:9 hero gameplay frame from each MP4.
3. Composites 1280x720 high-CTR YouTube thumbnails:
   - Crisp graded gameplay hero frame (subtle left/bottom vignette for legibility)
   - Flipped/scaled Kei mascot cutout anchored cleanly on the right edge with subtle
     vibe-matched rim glow & drop shadow
   - Frosted glass HUD Reaction Pill (Kei's 2-4 word reaction + stat chip + tiny
     glowing firefly status dot + RadiCalzMad micro-badge)
   - Big razor-sharp bold headline text (zero AI gibberish!)
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

VibeKey = Literal["hype_ace", "chill_zen", "throwback_vault", "tilt_chaos"]

PROJECT_DIR = Path(__file__).resolve().parent.parent
THUMBS_DIR = PROJECT_DIR / "thumbnails"
REFS_DIR = THUMBS_DIR / "refs"
CUTOUTS_DIR = THUMBS_DIR / "cutouts"
FRAMES_DIR = THUMBS_DIR / "frames"
FINALS_DIR = THUMBS_DIR / "finals"
OUTPUT_SHORTS_DIR = Path(r"Z:\Coding\Weekend Stuff\output\shorts")

for d in (REFS_DIR, CUTOUTS_DIR, FRAMES_DIR, FINALS_DIR):
    d.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class VibeStyle:
    accent: tuple[int, int, int]
    accent_2: tuple[int, int, int]
    badge_label: str
    tint: tuple[int, int, int, int]
    glass_bg: tuple[int, int, int, int]
    flip_x: bool = False


VIBES: dict[VibeKey, VibeStyle] = {
    "hype_ace": VibeStyle(
        accent=(0, 232, 255),       # electric cyan
        accent_2=(255, 196, 61),    # firefly amber
        badge_label="ACE / HYPE",
        tint=(6, 22, 38, 95),
        glass_bg=(9, 14, 24, 205),
    ),
    "chill_zen": VibeStyle(
        accent=(255, 196, 92),      # golden-hour amber
        accent_2=(118, 224, 208),   # soft jade/cyan
        badge_label="CHILL / FLOW",
        tint=(28, 20, 12, 85),
        glass_bg=(16, 14, 18, 200),
    ),
    "throwback_vault": VibeStyle(
        accent=(255, 152, 74),      # retro sunset coral-amber
        accent_2=(255, 222, 125),   # warm gold
        badge_label="VAULT REEL",
        tint=(30, 16, 12, 90),
        glass_bg=(18, 13, 16, 205),
    ),
    "tilt_chaos": VibeStyle(
        accent=(255, 72, 102),      # valorant crimson-rose
        accent_2=(255, 190, 68),    # warning amber
        badge_label="CHAOS / TILT",
        tint=(28, 8, 18, 105),
        glass_bg=(18, 10, 16, 212),
    ),
}


@dataclass(frozen=True)
class VideoThumbSpec:
    video_id: str
    mp4: str
    vibe: VibeKey
    kei_quote: str
    headline: str
    stat_chip: str
    sub_tag: str
    frame_pct: float = 0.42


VIDEOS: list[VideoThumbSpec] = [
    VideoThumbSpec("wh-oYIkJeC0", "op_m03_hush_abyss_36k_16x9.mp4", "hype_ace",
                   "36 kills... did he win?!", "36 KILLS", "HUSH • ABYSS • 50% HS", "FULL MATCH"),
    VideoThumbSpec("esOczb_Ih8I", "op_m01_chamber_haven_30k_16x9.mp4", "hype_ace",
                   "30K Chamber?! Lock in.", "30 KILLS", "CHAMBER • HAVEN", "FULL MATCH"),
    VideoThumbSpec("cfpXPNWZIlo", "op_m02_hush_lotus_26k_16x9.mp4", "chill_zen",
                   "26K Hush... win or L?", "26K LOTUS", "HUSH • 42% HS", "FULL MATCH"),
    VideoThumbSpec("3BzZf60dU2w", "op_m07_hush_bind_16k_16x9.mp4", "chill_zen",
                   "Quiet 16K... wait for it.", "16K BIND", "HUSH • 50% HS", "FULL MATCH"),
    VideoThumbSpec("H8hRgfB6BoI", "op_m08_hush_summit_22k_16x9.mp4", "hype_ace",
                   "64% headshots is illegal.", "64% HS", "HUSH • SUMMIT • 22K", "FULL MATCH"),
    VideoThumbSpec("e5D_TJr2Hgk", "op_m09_hush_abyss_21k_16x9.mp4", "tilt_chaos",
                   "Abyss again? Brace yourself.", "21K ABYSS", "HUSH • 15 DEATHS", "FULL MATCH"),
    VideoThumbSpec("UzZImxfk4Vc", "op_m10_hush_corrode_25k_16x9.mp4", "throwback_vault",
                   "56% HS on Corrode...", "25K CORRODE", "HUSH • 56% HS", "FULL MATCH"),
    VideoThumbSpec("ps4mhaaOCPs", "op_m11_reyna_sunset_22k_16x9.mp4", "tilt_chaos",
                   "64% HS... was it enough?!", "64% HS?!", "REYNA • SUNSET • 22K", "FULL MATCH"),
    VideoThumbSpec("UrklD55H3SU", "beat_cross_era_vault_16x9.mp4", "chill_zen",
                   "3 years of Radi clips.", "2023→2026", "2 ACES + 4 CLUTCHES", "VAULT REEL"),
    VideoThumbSpec("2-NQ2-2HGgk", "beat_23_throwback_aces_16x9.mp4", "throwback_vault",
                   "2023 Radi was unhinged.", "5 ACES", "2023 VAULT + 2HP 4K", "THROWBACK"),
    VideoThumbSpec("-R7J4GP5P8M", "beat_26_vault_aces_16x9.mp4", "throwback_vault",
                   "Vaulted way too long.", "3 ACES + 3×4K", "APR–AUG 2026", "VAULT REEL"),
    VideoThumbSpec("0hPtKxJDK8M", "eggwick_3_aces_youtube_16x9.mp4", "hype_ace",
                   "3 back-to-back aces.", "3 ACES", "HAVEN • BIND • LOTUS", "HIGHLIGHTS"),
    VideoThumbSpec("5-paI0YMEb8", "beat_batch2_aces_clutches_16x9.mp4", "hype_ace",
                   "Stop. He's actually cracked.", "3 ACES + 2", "EVERY KILL SHOWN", "MONTAGE"),
    VideoThumbSpec("IRKvwM6auLo", "beat_six_aces_each_kill_16x9.mp4", "hype_ace",
                   "30 kills. Zero skips.", "6 ACES", "ALL 30 KILLS SHOWN", "MONTAGE"),
    VideoThumbSpec("jOPLj99dNOU", "november_aces_and_chaos_16x9.mp4", "tilt_chaos",
                   "0.80s left?! Pure chaos.", "0.80s LEFT", "5K ACE + CHAOS", "HIGHLIGHTS"),
]


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    fonts_dir = Path(r"C:\Windows\Fonts")
    for name in candidates:
        p = fonts_dir / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def remove_flat_studio_bg(src_path: Path, dst_path: Path, tol: float = 34.0) -> Path:
    """
    Border-seeded flood fill to cleanly remove flat studio grey backdrops (#DCE1E8)
    while preserving interior whites/highlights (e.g. cream cardigan, eyes, teeth).
    Includes 1px edge alpha feathering & light-grey halo decontamination.
    """
    im = Image.open(src_path).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    rgb = arr[:, :, :3]

    # Sample median background color from the 4 corners (top-left, top-right, bottom margins)
    samples = np.concatenate([
        rgb[:16, :16].reshape(-1, 3),
        rgb[:16, -16:].reshape(-1, 3),
        rgb[h // 2 - 8 : h // 2 + 8, :8].reshape(-1, 3),
        rgb[h // 2 - 8 : h // 2 + 8, -8:].reshape(-1, 3),
    ], axis=0)
    bg_color = np.median(samples, axis=0)

    # Color distance from studio backdrop
    dist = np.linalg.norm(rgb - bg_color, axis=2)

    # Slight chroma check so desaturated light grey separates cleanly from tinted skin/hair
    is_bg_cand = dist < tol

    # BFS flood fill strictly from image borders (so enclosed cream clothing stays opaque!)
    bg_mask = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if is_bg_cand[0, x]:
            bg_mask[0, x] = True
            q.append((0, x))
        if is_bg_cand[h - 1, x]:
            bg_mask[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg_cand[y, 0] and not bg_mask[y, 0]:
            bg_mask[y, 0] = True
            q.append((y, 0))
        if is_bg_cand[y, w - 1] and not bg_mask[y, w - 1]:
            bg_mask[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg_mask[ny, nx] and is_bg_cand[ny, nx]:
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    # Also catch trapped small flat-grey pockets (between hair curls or peace-sign fingers)
    chroma = np.max(rgb, axis=2) - np.min(rgb, axis=2)
    lum = rgb.mean(axis=2)
    bg_lum = bg_color.mean()
    edge_zone = np.array(
        Image.fromarray((bg_mask.astype(np.uint8) * 255)).filter(ImageFilter.MaxFilter(29))
    ) > 128
    hair_gap = (dist < 18.0) & (chroma < 18) & (np.abs(lum - bg_lum) < 10.0) & edge_zone
    # Enclosed pure studio-grey gaps (e.g. between fingers or hair loops) that match corner color closely
    bg_chroma = float(bg_color.max() - bg_color.min())
    enclosed_pocket = (dist < 10.5) & (np.abs(chroma - bg_chroma) < 6.5) & (np.abs(lum - bg_lum) < 6.5)
    bg_mask = bg_mask | hair_gap | enclosed_pocket

    alpha = (~bg_mask).astype(np.float32) * 255.0

    # Soften boundary by 1.2px and decontaminate light-grey fringe pixels
    alpha_img = Image.fromarray(alpha.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=0.8))
    alpha_smooth = np.array(alpha_img, dtype=np.float32)
    # Keep solid core fully opaque, only feather border
    solid_core = (~bg_mask) & (
        np.array(Image.fromarray((bg_mask.astype(np.uint8) * 255)).filter(ImageFilter.MaxFilter(3))) == 0
    )
    alpha_smooth[solid_core] = 255.0
    alpha_smooth[bg_mask] = np.minimum(alpha_smooth[bg_mask], 0.0)

    # Decontaminate edge pixels slightly toward darker luminance to kill white halos on dark thumbnails
    edge_px = (~bg_mask) & (alpha_smooth < 250) & (alpha_smooth > 0)
    out_rgb = rgb.copy()
    if np.any(edge_px):
        a_norm = np.clip(alpha_smooth[edge_px][:, None] / 255.0, 0.25, 1.0)
        out_rgb[edge_px] = np.clip((out_rgb[edge_px] - (1.0 - a_norm) * bg_color) / a_norm, 0, 255)

    out = np.dstack([out_rgb.astype(np.uint8), alpha_smooth.astype(np.uint8)])
    Image.fromarray(out, mode="RGBA").save(dst_path)
    return dst_path


def get_duration(mp4: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(mp4),
    ], text=True).strip()
    return float(out)


def extract_best_frame(mp4: Path, out_jpg: Path, force: bool = False) -> Path:
    if out_jpg.exists() and not force:
        return out_jpg
    dur = get_duration(mp4)
    # Sample 4 clean mid-match moments (avoid intro/outro cards)
    best_score = -1.0
    best_tmp: Path | None = None
    tmp_dir = FRAMES_DIR / "_tmp"
    tmp_dir.mkdir(exist_ok=True)
    for i, pct in enumerate((0.24, 0.39, 0.56, 0.72)):
        ts = max(5.0, min(dur - 8.0, dur * pct))
        cand = tmp_dir / f"{out_jpg.stem}_{i}.jpg"
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(mp4),
            "-frames:v", "1", "-q:v", "2", "-vf", "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720",
            str(cand),
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        arr = np.array(Image.open(cand).convert("RGB"), dtype=np.float32)
        gray = arr.mean(axis=2)
        mean_l = float(gray.mean())
        # Reject near-black fades or white flashbang frames
        if mean_l < 28 or mean_l > 215:
            score = -1.0
        else:
            # Prefer high local contrast / sharp gunfight detail + saturated color
            gx = np.abs(np.diff(gray, axis=1)).mean()
            gy = np.abs(np.diff(gray, axis=0)).mean()
            sat = (arr.max(axis=2) - arr.min(axis=2)).mean()
            exposure_bonus = 1.0 - abs(mean_l - 98.0) / 140.0
            score = (gx + gy) * 1.4 + sat * 0.45 + exposure_bonus * 12.0
        if score > best_score:
            best_score = score
            best_tmp = cand
    if best_tmp is None:
        best_tmp = tmp_dir / f"{out_jpg.stem}_0.jpg"
    best_tmp.replace(out_jpg)
    for f in tmp_dir.glob(f"{out_jpg.stem}_*.jpg"):
        f.unlink(missing_ok=True)
    return out_jpg


def draw_glow(canvas: Image.Image, mask_alpha: Image.Image, color: tuple[int, int, int],
              radius: int = 24, strength: float = 0.55, offset: tuple[int, int] = (0, 0)) -> None:
    glow_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    solid = Image.new("RGBA", canvas.size, (*color, 255))
    shifted = Image.new("L", canvas.size, 0)
    shifted.paste(mask_alpha, offset)
    blurred = shifted.filter(ImageFilter.GaussianBlur(radius=radius))
    blurred = blurred.point(lambda p: int(p * strength))
    glow_layer.paste(solid, (0, 0), mask=blurred)
    canvas.alpha_composite(glow_layer)


def composite_thumbnail(spec: VideoThumbSpec, cutout_map: dict[VibeKey, Path]) -> Path:
    W, H = 1280, 720
    style = VIBES[spec.vibe]

    frame_path = extract_best_frame(OUTPUT_SHORTS_DIR / spec.mp4, FRAMES_DIR / f"{spec.video_id}.jpg")
    bg = Image.open(frame_path).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)

    # Subtle optical depth blur so baked-in gameplay captions/HUD don't fight our crisp typography
    bg_rgb = bg.convert("RGB").filter(ImageFilter.GaussianBlur(radius=1.8))
    bg_rgb = ImageEnhance.Contrast(bg_rgb).enhance(1.18)
    bg_rgb = ImageEnhance.Color(bg_rgb).enhance(1.24)
    canvas = bg_rgb.convert("RGBA")

    # Atmospheric left-to-right gradient scrim so typography + glass pill pop hard
    # while leaving center-upper gameplay action clear
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for x in range(W):
        t = x / (W - 1)
        left_dark = max(0.0, 1.0 - t / 0.65)
        a_left = int((left_dark ** 1.35) * 212)
        right_tint = max(0.0, (t - 0.52) / 0.48)
        a_right = int((right_tint ** 1.55) * 95)
        sd.line([(x, 0), (x, H)], fill=(8, 11, 18, min(228, a_left + a_right)))

    # Bottom + top subtle vignettes on separate layer (zero horizontal seam)
    v_scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(v_scrim)
    for y in range(115):
        ty = 1.0 - (y / 115.0)
        vd.line([(0, y), (W, y)], fill=(6, 9, 16, int((ty ** 1.6) * 115)))
    for y in range(H - 210, H):
        ty = (y - (H - 210)) / 210
        vd.line([(0, y), (W, y)], fill=(6, 9, 16, int((ty ** 1.3) * 165)))
    canvas.alpha_composite(scrim)
    canvas.alpha_composite(v_scrim)

    # Subtle vibe color wash on right side behind Kei
    wash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    wd.ellipse([660, -80, 1460, 790], fill=(*style.accent, 68))
    wd.ellipse([860, 260, 1420, 860], fill=(*style.accent_2, 52))
    wash = wash.filter(ImageFilter.GaussianBlur(radius=95))
    canvas.alpha_composite(wash)

    # Soft diagonal accent beam framing Kei (subtle, sleek, never distracting)
    slash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sld = ImageDraw.Draw(slash)
    sld.polygon([(780, 0), (792, 0), (656, H), (644, H)], fill=(*style.accent, 58))
    slash_blur = slash.filter(ImageFilter.GaussianBlur(radius=18))
    canvas.alpha_composite(slash_blur)
    canvas.alpha_composite(slash)

    # Place Kei cutout on the RIGHT side (facing left toward gameplay & HUD pill!)
    cutout_path = cutout_map[spec.vibe]
    kei = Image.open(cutout_path).convert("RGBA")
    # Auto-trim transparent top/sides slightly so framing is tight and consistent
    bbox = kei.getbbox()
    if bbox:
        kei = kei.crop(bbox)
    if style.flip_x:
        kei = kei.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    # Scale Kei so she fills ~108% of thumbnail height (big, bold, magnetic presence)
    target_h = int(H * 1.07)
    scale = target_h / kei.height
    kei = kei.resize((int(kei.width * scale), target_h), Image.Resampling.LANCZOS)
    kx = W - kei.width + 26
    ky = 12

    # Crisp dark depth shadow + glowing vibe rim behind Kei
    kei_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    kei_layer.alpha_composite(kei, (kx, ky))
    kei_alpha = kei_layer.split()[3]
    draw_glow(canvas, kei_alpha, (0, 0, 0), radius=24, strength=0.72, offset=(-10, 8))
    draw_glow(canvas, kei_alpha, style.accent, radius=18, strength=0.45, offset=(-5, 0))
    canvas.alpha_composite(kei_layer)

    # --- Typography & Glass HUD Reaction Pill (left half, crisp vector rendering!) ---
    font_brand = load_font(["bahnschrift.ttf", "segoeuib.ttf", "arialbd.ttf"], 22)
    font_sub = load_font(["bahnschrift.ttf", "arialbd.ttf"], 24)
    font_headline = load_font(["impact.ttf", "ariblk.ttf", "seguibl.ttf"], 112)
    font_chip = load_font(["bahnschrift.ttf", "segoeuib.ttf", "arialbd.ttf"], 27)
    font_quote = load_font(["segoeuib.ttf", "arialbd.ttf"], 31)
    font_kei_tag = load_font(["consolab.ttf", "bahnschrift.ttf", "arialbd.ttf"], 19)

    draw = ImageDraw.Draw(canvas)

    # Top-left micro tag (sub_tag + vibe badge)
    tx, ty = 52, 46
    pill_text = f"{spec.sub_tag}  •  {style.badge_label}"
    bb = draw.textbbox((0, 0), pill_text, font=font_brand)
    pw = (bb[2] - bb[0]) + 42
    draw.rounded_rectangle([tx, ty, tx + pw, ty + 42], radius=21,
                           fill=(10, 15, 24, 210), outline=(*style.accent, 215), width=2)
    draw.ellipse([tx + 15, ty + 15, tx + 27, ty + 27], fill=(*style.accent_2, 255))
    draw.text((tx + 35, ty + 8), pill_text, font=font_brand, fill=(242, 247, 255, 255))

    # Big bold main headline (max impact even at mobile thumbnail size!)
    hl = spec.headline
    hl_size = 116 if len(hl) <= 10 else 96 if len(hl) <= 14 else 80
    font_hl = load_font(["impact.ttf", "ariblk.ttf", "seguibl.ttf"], hl_size)
    hx, hy = 52, 128
    # Drop shadow + thick dark outline
    draw.text((hx + 6, hy + 7), hl, font=font_hl, fill=(0, 0, 0, 210))
    draw.text((hx, hy), hl, font=font_hl, fill=(255, 255, 255, 255),
              stroke_width=4, stroke_fill=(6, 9, 16, 255))

    # Vibrant stat chip under headline
    sy = hy + hl_size + 28
    sb = draw.textbbox((0, 0), spec.stat_chip, font=font_chip)
    sw = (sb[2] - sb[0]) + 36
    draw.rounded_rectangle([hx, sy, hx + sw, sy + 48], radius=10,
                           fill=(*style.accent, 245))
    draw.text((hx + 18, sy + 9), spec.stat_chip, font=font_chip, fill=(8, 12, 20, 255))

    # Frosted Glass HUD Reaction Tab (Kei's live commentary!)
    qx, qy = 52, 468
    q_display = f"“{spec.kei_quote}”"
    q_max_w = 640
    qb = draw.textbbox((0, 0), q_display, font=font_quote)
    qw = min(q_max_w, max(380, (qb[2] - qb[0]) + 78))
    qh = 122

    # Sample background under glass card, blur it for genuine frosted glass look!
    crop_box = (qx, qy, qx + qw, qy + qh)
    glass_bg = canvas.crop(crop_box).filter(ImageFilter.GaussianBlur(radius=14))
    mask = Image.new("L", (qw, qh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, qw - 1, qh - 1], radius=22, fill=255)
    tint_layer = Image.new("RGBA", (qw, qh), style.glass_bg)
    glass_bg.alpha_composite(tint_layer)

    # Outer soft drop shadow under glass card
    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow_layer).rounded_rectangle(
        [qx - 2, qy + 8, qx + qw + 2, qy + qh + 10], radius=24, fill=(0, 0, 0, 145)
    )
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=14))
    canvas.alpha_composite(shadow_layer)

    canvas.paste(glass_bg, (qx, qy), mask=mask)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([qx, qy, qx + qw, qy + qh], radius=22,
                           outline=(*style.accent, 210), width=2)
    # Left glowing vertical accent bar inside HUD card
    draw.rounded_rectangle([qx + 14, qy + 18, qx + 21, qy + qh - 18], radius=4,
                           fill=(*style.accent_2, 255))

    # Mini speech pointer notch on right edge pointing toward Kei
    notch_y = qy + qh // 2
    draw.polygon([(qx + qw - 2, notch_y - 12), (qx + qw + 20, notch_y + 2), (qx + qw - 2, notch_y + 14)],
                 fill=(*style.accent, 225))

    # Tiny "KEI // LIVE REACTION" label + dot
    draw.ellipse([qx + 34, qy + 21, qx + 44, qy + 31], fill=(*style.accent_2, 255))
    draw.text((qx + 52, qy + 16), "KEI  //  REACTION", font=font_kei_tag,
              fill=(*style.accent_2, 255))
    draw.text((qx + 34, qy + 52), q_display, font=font_quote,
              fill=(255, 255, 255, 255))

    # Bottom-left subtle channel tag
    draw.text((54, H - 52), "RADICALZMAD", font=font_sub, fill=(215, 226, 240, 215))

    out_jpg = FINALS_DIR / f"{spec.video_id}.jpg"
    canvas.convert("RGB").save(out_jpg, format="JPEG", quality=93, optimize=True)
    return out_jpg


def build_all(target_ids: list[str] | None = None, upload: bool = False) -> None:
    # Build transparent cutouts for every available ref image
    cutout_map: dict[VibeKey, Path] = {}
    for vibe in VIBES:
        ref = REFS_DIR / f"kei_{vibe}.jpg"
        if not ref.exists():
            print(f"[SKIP] Missing ref for {vibe}: {ref}")
            continue
        cut = CUTOUTS_DIR / f"kei_{vibe}.png"
        print(f"[CUTOUT] {ref.name} -> {cut.name}")
        remove_flat_studio_bg(ref, cut)
        cutout_map[vibe] = cut

    if not cutout_map:
        print("[ERROR] No Kei reference images found in thumbnails/refs/")
        sys.exit(1)

    results = []
    for spec in VIDEOS:
        if target_ids and spec.video_id not in target_ids:
            continue
        if spec.vibe not in cutout_map:
            print(f"[WAIT] {spec.video_id} needs missing vibe '{spec.vibe}'")
            continue
        out = composite_thumbnail(spec, cutout_map)
        print(f"[THUMB] {spec.video_id} ({spec.vibe}) -> {out.name} ({out.stat().st_size // 1024} KB)")
        results.append((spec.video_id, out))

    if upload and results:
        uploader = PROJECT_DIR / "scripts" / "youtube_upload.py"
        venv_py = PROJECT_DIR / ".venv" / "Scripts" / "python.exe"
        for vid_id, jpg in results:
            print(f"[UPLOAD] Setting thumbnail on {vid_id}...")
            subprocess.run([str(venv_py), str(uploader), "--video-id", vid_id, "--thumbnail", str(jpg)], check=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    do_upload = "--upload" in args
    ids = [a for a in args if not a.startswith("--")] or None
    build_all(target_ids=ids, upload=do_upload)
