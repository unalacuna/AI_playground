import subprocess
from pathlib import Path

import pytest

from instagram_agent import media


@pytest.fixture
def sample_video(tmp_path) -> Path:
    """Синтетическое короткое видео со звуком, сгенерированное ffmpeg (без сети)."""
    video_path = tmp_path / "sample.mp4"
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        "testsrc=duration=6:size=64x64:rate=10",
        "-f",
        "lavfi",
        "-i",
        "sine=frequency=440:duration=6",
        "-shortest",
        str(video_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return video_path


def test_extract_frames(sample_video, tmp_path):
    frames = media.extract_frames(sample_video, tmp_path / "frames", interval_seconds=2.0)
    assert len(frames) >= 2
    for timestamp, frame_path in frames:
        assert frame_path.exists()
        assert isinstance(timestamp, float)


def test_extract_audio(sample_video, tmp_path):
    audio_path = media.extract_audio(sample_video, tmp_path / "audio.wav")
    assert audio_path.exists()
    assert audio_path.stat().st_size > 0
