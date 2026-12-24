import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw

SWEEP = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_archive\archive_sweep.json")
OUT = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_archive\ace_audit")
OUT.mkdir(parents=True, exist_ok=True)

VF = (
    "scale=480:270,"
    "zscale=t=linear:npl=100,format=gbrpf32le,"
    "zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
    "zscale=t=bt709:m=bt709:r=tv,format=rgb24"
)

def grab_row(entry):
    clip = entry["clip"]
    name = entry["name"]
    dur = float(entry["dur"])
    # Grab 4 tail timestamps + top banner hit if earlier
    times = [max(2, int(dur) - d) for d in (32, 22, 14, 6)]
    tiles = []
    for t in times:
        p = subprocess.run(
            ["ffmpeg", "-y", "-ss", str(t), "-i", clip, "-frames:v", "1", "-vf", VF, "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
            capture_output=True
        )
        if p.returncode == 0 and len(p.stdout) >= 480 * 270 * 3:
            im = Image.frombytes("RGB", (480, 270), p.stdout[: 480 * 270 * 3])
        else:
            im = Image.new("RGB", (480, 270), (20, 20, 20))
        d = ImageDraw.Draw(im)
        d.rectangle([4, 4, 240, 28], fill=(0, 0, 0))
        short_n = name.replace("Valorant ", "").replace(".DVR.mp4", "")
        d.text((8, 8), f"{short_n} @ {t}s", fill=(255, 230, 0))
        tiles.append(im)
    return (name, tiles)

def main():
    t0 = time.time()
    entries = json.loads(SWEEP.read_text(encoding="utf-8"))
    with ThreadPoolExecutor(max_workers=6) as ex:
        rows = list(ex.map(grab_row, entries))

    # Pack 5 clips (5 rows x 4 cols) per JPEG => 6 JPEGs total
    for idx in range(0, len(rows), 5):
        chunk = rows[idx : idx + 5]
        sheet = Image.new("RGB", (4 * 480, len(chunk) * 270), (10, 10, 15))
        for r_i, (_, tiles) in enumerate(chunk):
            for c_i, tile in enumerate(tiles):
                sheet.paste(tile, (c_i * 480, r_i * 270))
        out_p = OUT / f"audit_{idx//5 + 1}.jpg"
        sheet.save(out_p, quality=88)
        print("[AUDIT]", out_p.name, flush=True)
    print(f"DONE_AUDIT in {time.time()-t0:.1f}s", flush=True)

if __name__ == "__main__":
    main()
