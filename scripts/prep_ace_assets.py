import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NV = Path(r"C:\Users\anura\Videos\NVIDIA\Valorant")
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\public\ace_clips")
OUT_DIR.mkdir(parents=True, exist_ok=True)

CLIPS = [
    ("ace1_corrode_dragon.mp4", NV / "Valorant 2026.06.02 - 16.32.23.02.DVR.mp4", 275.0, 24.5),
    ("ace2_abyss_empress.mp4", NV / "Valorant 2026.06.22 - 22.50.22.03.DVR.mp4", 246.0, 43.5),
    ("ace3_lotus_empress.mp4", NV / "Valorant 2026.05.29 - 20.10.24.02.DVR.mp4", 257.5, 39.0),
    ("ace4_ascent_neon.mp4", NV / "Valorant 2026.05.02 - 18.22.40.04.DVR.mp4", 206.5, 53.0),
    ("ace5_split_phantom.mp4", NV / "Valorant 2026.04.24 - 18.28.33.07.DVR.mp4", 263.0, 34.5),
    ("ace6_split_sheriff.mp4", NV / "Valorant 2026.04.24 - 18.09.30.06.DVR.mp4", 256.5, 29.0),
]

VF = (
    "fps=60,"
    "zscale=t=linear:npl=100,format=gbrpf32le,"
    "zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
    "zscale=t=bt709:m=bt709:r=tv,"
    "eq=contrast=1.10:saturation=1.22:brightness=0.02,"
    "unsharp=3:3:0.35:3:3:0.0,"
    "format=yuv420p"
)

AF = "acompressor=threshold=-20dB:ratio=2.8:attack=5:release=120:makeup=2,alimiter=limit=0.92"


def process_clip(spec):
    out_name, src, ss, dur = spec
    out_p = OUT_DIR / out_name
    t0 = time.time()
    cmd = [
        "ffmpeg", "-y", "-ss", f"{ss:.2f}", "-t", f"{dur:.2f}", "-i", str(src),
        "-vf", VF,
        "-af", AF,
        "-c:v", "libx264", "-preset", "fast", "-crf", "17",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        str(out_p),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[ERR] {out_name}: {res.stderr[-300:]}", flush=True)
        return False
    mb = out_p.stat().st_size / (1024 * 1024)
    print(f"[OK] {out_name:24s} | {mb:5.1f} MB | {time.time()-t0:4.1f}s", flush=True)
    return True


if __name__ == "__main__":
    t_all = time.time()
    with ThreadPoolExecutor(max_workers=3) as ex:
        results = list(ex.map(process_clip, CLIPS))
    print(f"DONE_ACE_PREP {sum(results)}/{len(CLIPS)} in {time.time()-t_all:.1f}s", flush=True)
