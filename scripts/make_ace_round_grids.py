import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw

NV = Path(r"C:\Users\anura\Videos\NVIDIA\Valorant")
OUT = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_archive\ace_rounds")
OUT.mkdir(parents=True, exist_ok=True)

CANDIDATES = [
    ("a1_jun02_corrode_dragon", NV / "Valorant 2026.06.02 - 16.32.23.02.DVR.mp4", 200, 296, 3),
    ("a2_jun22_corrode_ace", NV / "Valorant 2026.06.22 - 22.50.22.03.DVR.mp4", 195, 291, 3),
    ("a3_may29_lotus_empress", NV / "Valorant 2026.05.29 - 20.10.24.02.DVR.mp4", 200, 296, 3),
    ("a4_may02_ascent_ace", NV / "Valorant 2026.05.02 - 18.22.40.04.DVR.mp4", 170, 263, 3),
    ("a5_apr24_1828_icebox", NV / "Valorant 2026.04.24 - 18.28.33.07.DVR.mp4", 200, 296, 3),
    ("a6_apr24_1809_sheriff", NV / "Valorant 2026.04.24 - 18.09.30.06.DVR.mp4", 192, 285, 3),
]

VF = (
    "scale=448:252,"
    "zscale=t=linear:npl=100,format=gbrpf32le,"
    "zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
    "zscale=t=bt709:m=bt709:r=tv,format=rgb24"
)

def build_grid(spec):
    tag, clip, t0, t1, step = spec
    times = list(range(t0, t1 + 1, step))
    tiles = []
    for t in times:
        p = subprocess.run(
            ["ffmpeg", "-y", "-ss", str(t), "-i", str(clip), "-frames:v", "1", "-vf", VF, "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
            capture_output=True
        )
        if p.returncode == 0 and len(p.stdout) >= 448 * 252 * 3:
            im = Image.frombytes("RGB", (448, 252), p.stdout[: 448 * 252 * 3])
        else:
            im = Image.new("RGB", (448, 252), (20, 20, 20))
        d = ImageDraw.Draw(im)
        d.rectangle([4, 4, 82, 26], fill=(0, 0, 0))
        d.text((8, 7), f"{t}s", fill=(255, 230, 0))
        tiles.append(im)

    cols = 4
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 448, rows * 252), (10, 10, 15))
    for i, tile in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet.paste(tile, (c * 448, r * 252))
    out_p = OUT / f"{tag}.jpg"
    sheet.save(out_p, quality=86)
    return out_p.name

if __name__ == "__main__":
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=6) as ex:
        for n in ex.map(build_grid, CANDIDATES):
            print("[ACE_ROUND]", n, flush=True)
    print(f"DONE in {time.time()-t0:.1f}s", flush=True)
