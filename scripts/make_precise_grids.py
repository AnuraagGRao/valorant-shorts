import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw

NV = Path(r"C:\Users\anura\Videos\NVIDIA\Valorant")
OUT = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_nov_dec\precise")
OUT.mkdir(parents=True, exist_ok=True)

WINDOWS = [
    ("w1_nov07_0021_ace", NV / "Valorant 2026.11.07 - 00.21.01.04.DVR.mp4", 226, 274),
    ("w2_nov28_1612_goty_ace", NV / "Valorant 2026.11.28 - 16.12.06.04.DVR.mp4", 242, 286),
    ("w2b_nov28_1612_pain4k", NV / "Valorant 2026.11.28 - 16.12.06.04.DVR.mp4", 150, 180),
    ("w3_nov28_1503_pistol4k", NV / "Valorant 2026.11.28 - 15.03.54.02.DVR.mp4", 226, 268),
    ("w4_nov07_1342_empress", NV / "Valorant 2026.11.07 - 13.42.40.02.DVR.mp4", 246, 294),
    ("w5_nov30_1604_360", NV / "Valorant 2026.11.30 - 16.04.49.02.DVR.mp4", 254, 284),
    ("w6_nov25_0428_4k", NV / "Valorant 2026.11.25 - 04.28.19.02.DVR.mp4", 2, 38),
]

VF = (
    "scale=480:270,"
    "zscale=t=linear:npl=100,format=gbrpf32le,"
    "zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
    "zscale=t=bt709:m=bt709:r=tv,format=rgb24"
)

def make_grid(spec):
    tag, clip, t0, t1 = spec
    # Step 2s across the window (max 24 tiles -> 4 cols x 6 rows)
    times = list(range(t0, t1 + 1, 2))
    tiles = []
    for t in times:
        p = subprocess.run(
            ["ffmpeg", "-y", "-ss", str(t), "-i", str(clip), "-frames:v", "1", "-vf", VF, "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
            capture_output=True
        )
        if p.returncode == 0 and len(p.stdout) >= 480 * 270 * 3:
            im = Image.frombytes("RGB", (480, 270), p.stdout[: 480 * 270 * 3])
        else:
            im = Image.new("RGB", (480, 270), (20, 20, 20))
        d = ImageDraw.Draw(im)
        d.rectangle([4, 4, 90, 28], fill=(0, 0, 0))
        d.text((10, 8), f"{t}s", fill=(255, 230, 0))
        tiles.append(im)

    cols = 4
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 480, rows * 270), (10, 10, 15))
    for i, tile in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet.paste(tile, (c * 480, r * 270))
    out_p = OUT / f"{tag}.jpg"
    sheet.save(out_p, quality=88)
    return out_p.name

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as ex:
        for n in ex.map(make_grid, WINDOWS):
            print("[GRID]", n, flush=True)
