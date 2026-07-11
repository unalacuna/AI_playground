"""Транскрипция аудио-дорожки reels в текст (локально, через faster-whisper)."""

from __future__ import annotations

from pathlib import Path
from typing import Optional


class Transcriber:
    """Ленивая обёртка над faster-whisper, чтобы модель грузилась только при первом использовании."""

    def __init__(self, model_size: str = "base"):
        self._model_size = model_size
        self._model = None

    def _load(self):
        if self._model is None:
            from faster_whisper import WhisperModel

            self._model = WhisperModel(self._model_size, device="cpu", compute_type="int8")
        return self._model

    def transcribe(self, audio_path: Path) -> str:
        model = self._load()
        segments, _ = model.transcribe(str(audio_path))
        return " ".join(segment.text.strip() for segment in segments).strip()
