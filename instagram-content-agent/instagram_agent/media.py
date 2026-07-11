"""Извлечение кадров и аудио из видео (reels) через ffmpeg."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import List, Tuple


def extract_frames(video_path: Path, output_dir: Path, interval_seconds: float = 3.0) -> List[Tuple[float, Path]]:
    """Извлекает кадры видео каждые ``interval_seconds`` секунд в ``output_dir``."""
    output_dir.mkdir(parents=True, exist_ok=True)
    pattern = output_dir / "frame_%04d.jpg"
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-vf",
        f"fps=1/{interval_seconds}",
        "-qscale:v",
        "2",
        str(pattern),
    ]
    subprocess.run(cmd, check=True, capture_output=True)

    frames = []
    for idx, frame_path in enumerate(sorted(output_dir.glob("frame_*.jpg"))):
        frames.append((idx * interval_seconds, frame_path))
    return frames


def extract_audio(video_path: Path, output_path: Path) -> Path:
    """Извлекает аудио-дорожку видео в WAV (16kHz mono) для транскрипции."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        "16000",
        "-ac",
        "1",
        str(output_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return output_path
