import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

NV = Path(r"C:\Users\anura\Videos\NVIDIA\Valorant")
NOV_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\public\nov_clips")
OUT = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_archive\batch2_1s")
OUT.mkdir(parents=True, exist_ok=True)

ARCHIVE_CANDS = [
    ("b1_apr24_1716_bind_ace", "Valorant 2026.04.24 - 17.16.05.04.DVR.mp4", 240, 290),
    ("b2_apr24_1801_5k", "Valorant 2026.04.24 - 18.01.51.05.DVR.mp4", 240, 290),
    ("b3_may08_1355_clutch", "Valorant 2026.05.08 - 13.55.03.03.DVR.mp4", 240, 290),
    ("b4_aug22_2237_clutch", "Valorant 2026.08.22 - 22.37.58.09.DVR.mp4", 240, 285),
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
        ["ffmpeg", "-y", "-ss", str(t0), "-t", str(dur), "-i", str(clip), "-vf", VF, "-q:v", "3", str(tmp_dir / "%03d.jpg")],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    tiles = []
    for idx, fp in enumerate(sorted(tmp_dir.glob("*.jpg"))):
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
    return out_p.name


def probe_sdr(fname: str):
    p = NOV_DIR / fname
    proc = subprocess.run(
        ["ffmpeg", "-v", "quiet", "-i", str(p), "-vf", "fps=10,scale=480:270", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
        capture_output=True,
    )
    fb = 480 * 270 * 3
    nf = len(proc.stdout) // fb
    arr = np.frombuffer(proc.stdout[: nf * fb], dtype=np.uint8).reshape((nf, 270, 480, 3)).astype(np.float32)
    kf = arr[:, 12:75, 360:478, :]
    teal = ((kf[:, :, :, 1] > kf[:, :, :, 0] + 18) & (kf[:, :, :, 1] > 90) & (kf[:, :, :, 2] > 65)).mean(axis=(1, 2)) * 100.0
    teal_d = np.maximum(0, np.diff(teal, prepend=teal[0]))
    hits = []
    for i in range(nf):
        if teal_d[i] > 1.2:
            t = round(i / 10.0, 1)
            if not hits or t - hits[-1][0] >= 0.8:
                hits.append((t, round(float(teal[i]), 2), round(float(teal_d[i]), 2)))
    print(f"=== SDR {fname} ({nf/10:.1f}s) ===", flush=True)
    for t, tp, td in hits:
        print(f"  t={t:5.1f}s | teal={tp:5.2f}% (+{td:4.2f})", flush=True)
    return hits


if __name__ == "__main__":
    t0 = time.time()
    sdr_res = {f: probe_sdr(f) for f in ["bind_empress_clutch.mp4", "ghost_22hp_4k.mp4"]}
    (OUT / "sdr_probe.json").write_text(json.dumps(sdr_res, indent=2), encoding="utf-8")
    with ThreadPoolExecutor(max_workers=2) as ex:
        for n in ex.map(make_grid, ARCHIVE_CANDS):
            print("[BATCH2_GRID]", n, flush=True)
    print(f"DONE_BATCH2_PROBE in {time.time()-t0:.1f}s", flush=True)
