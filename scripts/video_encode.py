"""Shared NVENC hardware-acceleration helpers for FFmpeg and Remotion."""

from __future__ import annotations

import functools
import os
import subprocess


def _force_cpu() -> bool:
    return os.environ.get("FORCE_CPU_ENCODE", "").strip().lower() in {"1", "true", "yes", "on"}


@functools.lru_cache(maxsize=1)
def nvenc_available() -> bool:
    """Probe h264_nvenc once and cache whether it works on this machine."""
    cmd = [
        "ffmpeg", "-hide_banner",
        "-f", "lavfi", "-i", "testsrc=duration=0.1:size=320x240:rate=30",
        "-c:v", "h264_nvenc",
        "-f", "null", "-",
    ]
    try:
        res = subprocess.run(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=10,
            check=False,
        )
        return res.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def h264_encode_args(cq: int = 19, preset: str = "p4") -> list[str]:
    """Return H.264 encoder args: NVENC when usable (and not forced CPU), else libx264."""
    if not _force_cpu() and nvenc_available():
        return [
            "-c:v", "h264_nvenc",
            "-preset", preset,
            "-rc", "vbr",
            "-cq", str(cq),
            "-b:v", "0",
            # FFmpeg 9 (installed 9.0.2) only accepts the hyphenated AQ options.
            "-spatial-aq", "1",
            "-temporal-aq", "1",
            "-pix_fmt", "yuv420p",
        ]
    return [
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", str(cq),
        "-pix_fmt", "yuv420p",
    ]


def remotion_hw_args(concurrency: int = 6) -> list[str]:
    """Return Remotion render flags for GPU acceleration, ANGLE GL and concurrency."""
    env_concurrency = os.environ.get("REMOTION_CONCURRENCY", "").strip()
    if env_concurrency:
        try:
            parsed = int(env_concurrency)
            if parsed > 0:
                concurrency = parsed
        except ValueError:
            pass
    return [
        "--hardware-acceleration=if-possible",
        "--gl=angle",
        f"--concurrency={concurrency}",
    ]
