import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(r"C:\Users\anura\Videos\Overwolf")
out = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\scripts\scan_archive\overwolf_top")
out.mkdir(parents=True, exist_ok=True)
top = sorted(root.rglob("*.mp4"), key=lambda p: p.stat().st_size, reverse=True)[:8]
info = []
for idx, p in enumerate(top):
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", str(p)],
        capture_output=True, text=True,
    )
    d = json.loads(r.stdout)
    dur = float(d["format"]["duration"])
    v = [s for s in d["streams"] if s["codec_type"] == "video"][0]
    info.append({
        "idx": idx + 1, "name": p.name, "path": str(p),
        "mb": round(p.stat().st_size / 1048576, 1), "dur": round(dur, 1),
        "w": v["width"], "h": v["height"], "fps": v["r_frame_rate"], "pix": v.get("pix_fmt"),
    })
    tiles = []
    for dt in [max(2, dur - 24), max(2, dur - 16), max(2, dur - 9), max(2, dur - 3)]:
        pr = subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{dt:.1f}", "-i", str(p), "-frames:v", "1", "-vf", "scale=448:252", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
            capture_output=True,
        )
        if pr.returncode == 0 and len(pr.stdout) >= 448 * 252 * 3:
            im = Image.frombytes("RGB", (448, 252), pr.stdout[: 448 * 252 * 3])
        else:
            im = Image.new("RGB", (448, 252), (20, 20, 20))
        dr = ImageDraw.Draw(im)
        dr.rectangle([4, 4, 210, 24], fill=(0, 0, 0))
        dr.text((8, 7), f"#{idx+1} {p.name[9:22]} @{dt:.0f}s", fill=(255, 230, 0))
        tiles.append(im)
    row = Image.new("RGB", (4 * 448, 252), (10, 10, 15))
    for c, tl in enumerate(tiles):
        row.paste(tl, (c * 448, 0))
    row.save(out / f"ow_{idx+1}.jpg", quality=85)

for s_i in (0, 4):
    sheet = Image.new("RGB", (4 * 448, 4 * 252), (10, 10, 15))
    for r_i in range(4):
        im = Image.open(out / f"ow_{s_i+r_i+1}.jpg")
        sheet.paste(im, (0, r_i * 252))
    sheet.save(out / f"overwolf_sheet_{s_i//4 + 1}.jpg", quality=86)

(out / "top8.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
for x in info:
    print(f"#{x['idx']} | {x['mb']}MB | {x['dur']}s | {x['w']}x{x['h']} {x['fps']} {x['pix']} | {x['name']}", flush=True)
