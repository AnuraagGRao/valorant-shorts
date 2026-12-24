import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NV = Path(r"C:\Users\anura\Videos\NVIDIA\Valorant")
OUT_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\public\nov_clips")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Exact curated windows from visual + Whisper audit (all untouched November 2026 clips!)
CLIPS = [
    # Cold open pain clip: 4K lost to 0.05s defuse + "I was waiting for you to die! I killed 3 in save round!"
    ("pain_cold_open.mp4", NV / "Valorant 2026.11.28 - 16.12.06.04.DVR.mp4", 169.0, 20.5),
    # Act 1 / Short: 22HP Ghost 4K on Corrode ("help me, help me... one more... I shot good")
    ("ghost_22hp_4k.mp4", NV / "Valorant 2026.11.25 - 04.28.19.02.DVR.mp4", 5.5, 31.0),
    # Act 2 / Short 3: Sunset Pistol 4K Clutch ("Why did you displace me, coward!" + HAHAHAHA W)
    ("sunset_pistol_4k.mp4", NV / "Valorant 2026.11.28 - 15.03.54.02.DVR.mp4", 227.5, 40.5),
    # Act 3 / Short 2: Ghost-Only 5K Ace ("Reverse Ace!")
    ("ghost_5k_ace.mp4", NV / "Valorant 2026.11.07 - 00.21.01.04.DVR.mp4", 226.0, 48.0),
    # Act 4 / Short 1: Lotus 11-8 -> 12-8 0.80s 5K Ace ("Oh my friend Ganesha... Game of the year edition!")
    ("lotus_goty_5k_ace.mp4", NV / "Valorant 2026.11.28 - 16.12.06.04.DVR.mp4", 252.0, 47.0),
    # Bonus Act / Bind Reyna Empress 1v4 Clutch Defuse
    ("bind_empress_clutch.mp4", NV / "Valorant 2026.11.07 - 13.42.40.02.DVR.mp4", 250.0, 45.0),
    # Outro Stinger: Sunset 360 Final Kill ("I always do 360 like this!")
    ("sunset_360_stinger.mp4", NV / "Valorant 2026.11.30 - 16.04.49.02.DVR.mp4", 270.0, 20.0),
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
    print(f"DONE_PREP {sum(results)}/{len(CLIPS)} in {time.time()-t_all:.1f}s", flush=True)
