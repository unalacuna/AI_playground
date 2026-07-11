"""Оркестратор: скачивание поста + извлечение содержимого картинок и reels."""

from __future__ import annotations

import contextlib
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import Optional

from . import downloader, media
from .transcribe import Transcriber
from .vision import VisionClient


@contextlib.contextmanager
def _media_dir(keep_media_dir: Optional[str]):
    if keep_media_dir:
        path = Path(keep_media_dir)
        path.mkdir(parents=True, exist_ok=True)
        yield str(path)
    else:
        with tempfile.TemporaryDirectory(prefix="ig-agent-") as tmp:
            yield tmp


class InstagramContentAgent:
    """Скачивает пост Instagram и извлекает содержимое картинок/reels.

    Компоненты (загрузка, vision, транскрипция) внедряются через конструктор,
    что позволяет подменять их в тестах и запускать агент частично (например,
    без вызова платных API через ``use_vision=False``).
    """

    def __init__(
        self,
        use_vision: bool = True,
        use_transcribe: bool = True,
        frame_interval: float = 3.0,
        whisper_model: str = "base",
        anthropic_api_key: Optional[str] = None,
        instagram_username: Optional[str] = None,
        instagram_password: Optional[str] = None,
    ):
        self.frame_interval = frame_interval
        self.instagram_username = instagram_username
        self.instagram_password = instagram_password
        self._vision = VisionClient(api_key=anthropic_api_key) if use_vision else None
        self._transcriber = Transcriber(model_size=whisper_model) if use_transcribe else None

    def analyze(self, url: str, keep_media_dir: Optional[str] = None) -> dict:
        with _media_dir(keep_media_dir) as download_dir:
            post = downloader.download_post(
                url,
                download_dir,
                username=self.instagram_username,
                password=self.instagram_password,
            )
            media_report = [self._analyze_media(item, Path(download_dir)) for item in post.media]

        return {
            "url": post.url,
            "shortcode": post.shortcode,
            "owner": post.owner,
            "caption": post.caption,
            "likes": post.likes,
            "comment_count": post.comment_count,
            "comments": [asdict(c) for c in post.comments],
            "media": media_report,
        }

    def _analyze_media(self, item: downloader.MediaItem, download_dir: Path) -> dict:
        if item.type == "image":
            description = self._safe_describe(item.path) if self._vision else None
            return {"type": "image", "path": str(item.path), "description": description}

        return self._analyze_video(item, download_dir)

    def _analyze_video(self, item: downloader.MediaItem, download_dir: Path) -> dict:
        work_dir = download_dir / f"_analysis_{item.index}"
        frames_report = []
        transcript = None

        if self._vision:
            frames = media.extract_frames(item.path, work_dir / "frames", self.frame_interval)
            frames_report = [
                {"timestamp": timestamp, "description": self._safe_describe(frame_path)}
                for timestamp, frame_path in frames
            ]

        if self._transcriber:
            try:
                audio_path = media.extract_audio(item.path, work_dir / "audio.wav")
                transcript = self._transcriber.transcribe(audio_path)
            except Exception as exc:  # видео может быть без звука или без корректного аудиопотока
                transcript = f"[транскрипция недоступна: {exc}]"

        return {
            "type": "video",
            "path": str(item.path),
            "frames": frames_report,
            "transcript": transcript,
        }

    def _safe_describe(self, image_path: Path) -> str:
        try:
            return self._vision.describe_image(image_path)
        except Exception as exc:
            return f"[описание недоступно: {exc}]"
