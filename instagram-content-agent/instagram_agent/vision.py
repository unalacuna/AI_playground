"""Описание содержимого изображений/кадров через мультимодальную LLM (Claude)."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Optional

from anthropic import Anthropic

DEFAULT_PROMPT = (
    "Опиши, что изображено на этой картинке. Если на изображении есть текст "
    "(скриншот кода, названия проектов, ссылки, подписи), перепиши его как "
    "можно точнее."
)

_MEDIA_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


class VisionClient:
    """Тонкая обёртка над Anthropic Messages API с изображением во входе."""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-5-sonnet-20241022"):
        self._client = Anthropic(api_key=api_key)
        self._model = model

    def describe_image(self, image_path: Path, prompt: str = DEFAULT_PROMPT) -> str:
        media_type = _MEDIA_TYPES.get(image_path.suffix.lower(), "image/jpeg")
        data = base64.b64encode(image_path.read_bytes()).decode("utf-8")

        response = self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {"type": "base64", "media_type": media_type, "data": data},
                        },
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        )
        return "".join(block.text for block in response.content if getattr(block, "type", "") == "text")
