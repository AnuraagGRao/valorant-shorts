import json
import subprocess
from pathlib import Path
import numpy as np

CLIPS_DIR = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\public\ace_clips")
OUT_JSON = CLIPS_DIR / "kill_probe_10fps.json"

FILES = [
    "ace1_corrode_dragon.mp4",
    "ace2_abyss_empress.mp4",
    "ace3_lotus_empress.mp4",
    "ace4_ascent_neon.mp4",
    "ace5_split_phantom.mp4",
    "ace6_split_sheriff.mp4",
]


def probe_clip(fname: str):
    p = CLIPS_DIR / fname
    proc = subprocess.run(
        ["ffmpeg", "-v", "quiet", "-i", str(p), "-vf", "fps=10,scale=480:270", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
        capture_output=True,
    )
    frame_bytes = 480 * 270 * 3
    n_frames = len(proc.stdout) // frame_bytes
    arr = np.frombuffer(proc.stdout[: n_frames * frame_bytes], dtype=np.uint8).reshape((n_frames, 270, 480, 3)).astype(np.float32)

    # Top-right killfeed green/teal border coverage (5 rows region)
    kf = arr[:, 12:75, 360:478, :]
    teal_mask = (kf[:, :, :, 1] > kf[:, :, :, 0] + 18) & (kf[:, :, :, 1] > 90) & (kf[:, :, :, 2] > 65)
    teal_series = teal_mask.mean(axis=(1, 2)) * 100.0

    # Bottom-center kill skull region flash/brightness
    skull = arr[:, 215:246, 222:258, :]
    skull_luma = skull.mean(axis=(1, 2, 3))
    skull_diff = np.abs(np.diff(skull_luma, prepend=skull_luma[0]))

    # Find local peaks in teal_series jumps (new killfeed entry added) + skull_diff
    teal_diff = np.maximum(0, np.diff(teal_series, prepend=teal_series[0]))
    events = []
    for i in range(n_frames):
        if teal_diff[i] > 1.2 or (skull_diff[i] > 8.0 and teal_series[i] > 1.5):
            t = round(i / 10.0, 1)
            events.append({"t": t, "teal_pct": round(float(teal_series[i]), 2), "teal_jump": round(float(teal_diff[i]), 2), "skull_jump": round(float(skull_diff[i]), 2)})

    # Cluster events within 0.8s
    clustered = []
    for ev in events:
        if not clustered or ev["t"] - clustered[-1]["t"] >= 0.8:
            clustered.append(ev)
        elif ev["teal_jump"] + ev["skull_jump"] * 0.2 > clustered[-1]["teal_jump"] + clustered[-1]["skull_jump"] * 0.2:
            clustered[-1] = ev

    print(f"=== {fname} ({n_frames/10:.1f}s) ===", flush=True)
    for c in clustered:
        print(f"  t={c['t']:5.1f}s | teal={c['teal_pct']:5.2f}% (+{c['teal_jump']:4.2f}) | skull_d={c['skull_jump']:5.2f}", flush=True)
    return clustered


if __name__ == "__main__":
    out = {f: probe_clip(f) for f in FILES}
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("DONE_KILL_PROBE_10FPS")
