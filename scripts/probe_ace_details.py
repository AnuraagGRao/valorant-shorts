import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw

NV = Path(r"C:\Users\anura\Videos\NVIDIA\Valorant")
SCAN_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_archive")
OUT = SCAN_DIR / "ace_1s"
OUT.mkdir(parents=True, exist_ok=True)

ACES = [
    ("a1_jun02_corrode_dragon", "Valorant 2026.06.02 - 16.32.23.02.DVR.mp4", 275, 298),
    ("a2_jun22_abyss_empress", "Valorant 2026.06.22 - 22.50.22.03.DVR.mp4", 244, 289),
    ("a3_may29_lotus_empress", "Valorant 2026.05.29 - 20.10.24.02.DVR.mp4", 258, 297),
    ("a4_may02_ascent_neon", "Valorant 2026.05.02 - 18.22.40.04.DVR.mp4", 205, 261),
    ("a5_apr24_1828_split_phantom", "Valorant 2026.04.24 - 18.28.33.07.DVR.mp4", 263, 297),
    ("a6_apr24_1809_split_sheriff", "Valorant 2026.04.24 - 18.09.30.06.DVR.mp4", 258, 287),
]

VF = (
    "fps=1,"
    "scale=384:216,"
    "zscale=t=linear:npl=100,format=gbrpf32le,"
    "zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
    "zscale=t=bt709:m=bt709:r=tv,format=rgb24"
)


def make_grid(spec):
    tag, fname, t0, t1 = spec
    clip = NV / fname
    dur = (t1 - t0) + 1
    tmp_dir = OUT / f"_tmp_{tag}"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-ss", str(t0), "-t", str(dur), "-i", str(clip),
            "-vf", VF, "-q:v", "3", str(tmp_dir / "%03d.jpg"),
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    tiles = []
    frames = sorted(tmp_dir.glob("*.jpg"))
    for idx, fp in enumerate(frames):
        t = t0 + idx
        im = Image.open(fp).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([4, 4, 64, 22], fill=(0, 0, 0))
        d.text((8, 6), f"{t}s", fill=(255, 230, 0))
        tiles.append(im)
        fp.unlink(missing_ok=True)
    tmp_dir.rmdir()

    cols = 5
    rows = max(1, (len(tiles) + cols - 1) // cols)
    sheet = Image.new("RGB", (cols * 384, rows * 216), (10, 10, 15))
    for i, tile in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet.paste(tile, (c * 384, r * 216))
    out_p = OUT / f"{tag}_1s.jpg"
    sheet.save(out_p, quality=85)
    return f"{out_p.name} ({len(tiles)} frames)"


def main():
    t_start = time.time()
    with ThreadPoolExecutor(max_workers=3) as ex:
        for info in ex.map(make_grid, ACES):
            print("[GRID_1S]", info, flush=True)
    print(f"DONE_GRIDS in {time.time()-t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
