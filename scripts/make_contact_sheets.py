import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_nov_dec\sheets")
OUT.mkdir(parents=True, exist_ok=True)

NV = Path(r"C:\Users\anura\Videos\NVIDIA\Valorant")

CANDIDATES = [
    ("01_nov07_0021_end", NV / "Valorant 2026.11.07 - 00.21.01.04.DVR.mp4", 246, 298, 5),
    ("02_nov07_0021_mid", NV / "Valorant 2026.11.07 - 00.21.01.04.DVR.mp4", 118, 160, 5),
    ("03_nov30_1604_360", NV / "Valorant 2026.11.30 - 16.04.49.02.DVR.mp4", 252, 299, 5),
    ("04_nov28_1612_goty", NV / "Valorant 2026.11.28 - 16.12.06.04.DVR.mp4", 250, 299, 5),
    ("05_nov28_1612_3k", NV / "Valorant 2026.11.28 - 16.12.06.04.DVR.mp4", 156, 200, 5),
    ("06_nov28_1503_coward", NV / "Valorant 2026.11.28 - 15.03.54.02.DVR.mp4", 248, 298, 5),
    ("07_nov25_1634_fell", NV / "Valorant 2026.11.25 - 16.34.19.02.DVR.mp4", 232, 298, 7),
    ("08_nov25_0428_early", NV / "Valorant 2026.11.25 - 04.28.19.02.DVR.mp4", 14, 54, 4),
    ("09_nov25_0428_end", NV / "Valorant 2026.11.25 - 04.28.19.02.DVR.mp4", 245, 298, 6),
    ("10_nov07_1342_end", NV / "Valorant 2026.11.07 - 13.42.40.02.DVR.mp4", 220, 298, 8),
    ("11_nov13_1803_lag", NV / "Valorant 2026.11.13 - 18.03.57.03.DVR.mp4", 214, 296, 8),
    ("12_nov11_0206_hs", NV / "Valorant 2026.11.11 - 02.06.24.05.DVR.mp4", 248, 298, 5),
    ("13_nov28_1545_end", NV / "Valorant 2026.11.28 - 15.45.27.03.DVR.mp4", 248, 298, 5),
    ("14_nov25_0442_end", NV / "Valorant 2026.11.25 - 04.42.01.03.DVR.mp4", 252, 299, 5),
]

VF_TONEMAP = (
    "scale=640:360,"
    "zscale=t=linear:npl=100,format=gbrpf32le,"
    "zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
    "zscale=t=bt709:m=bt709:r=tv,format=rgb24"
)

def build_sheet(spec):
    tag, clip, t_start, t_end, step = spec
    times = list(range(t_start, min(299, t_end + 1), step))[:10]
    tiles = []
    for t in times:
        p = subprocess.run(
            ["ffmpeg", "-y", "-ss", str(t), "-i", str(clip), "-frames:v", "1", "-vf", VF_TONEMAP, "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
            capture_output=True
        )
        if p.returncode == 0 and len(p.stdout) >= 640 * 360 * 3:
            im = Image.frombytes("RGB", (640, 360), p.stdout[: 640 * 360 * 3])
        else:
            im = Image.new("RGB", (640, 360), (20, 20, 20))
        draw = ImageDraw.Draw(im)
        draw.rectangle([6, 6, 130, 38], fill=(0, 0, 0))
        draw.text((14, 12), f"t = {t}s", fill=(255, 230, 0))
        tiles.append(im)

    cols = 2
    rows = (len(tiles) + 1) // 2
    sheet = Image.new("RGB", (cols * 640, rows * 360), (10, 10, 15))
    for i, tile in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet.paste(tile, (c * 640, r * 360))
    out_p = OUT / f"{tag}.jpg"
    sheet.save(out_p, quality=88)
    return out_p.name

if __name__ == "__main__":
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=6) as ex:
        for name in ex.map(build_sheet, CANDIDATES):
            print(f"[SHEET] {name}", flush=True)
    print(f"DONE_SHEETS in {time.time()-t0:.1f}s", flush=True)
