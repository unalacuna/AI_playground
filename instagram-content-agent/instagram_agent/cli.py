"""Командная строка: python -m instagram_agent.cli <url> [опции]."""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Optional, Sequence

from dotenv import load_dotenv

from .agent import InstagramContentAgent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="instagram-content-agent",
        description=(
            "Извлекает содержимое поста/reel Instagram: подпись, комментарии, "
            "описание изображений и транскрипт речи в видео."
        ),
    )
    parser.add_argument("url", help="Ссылка на пост/reel Instagram")
    parser.add_argument("--output", "-o", help="Путь для сохранения JSON-отчёта (по умолчанию — stdout)")
    parser.add_argument("--no-vision", action="store_true", help="Не вызывать vision-модель (Claude)")
    parser.add_argument("--no-transcribe", action="store_true", help="Не транскрибировать аудио reels")
    parser.add_argument("--frame-interval", type=float, default=3.0, help="Интервал между кадрами видео, сек")
    parser.add_argument("--whisper-model", default="base", help="Размер модели faster-whisper")
    parser.add_argument("--keep-media", help="Папка для сохранения скачанных медиафайлов")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args(argv)

    agent = InstagramContentAgent(
        use_vision=not args.no_vision,
        use_transcribe=not args.no_transcribe,
        frame_interval=args.frame_interval,
        whisper_model=args.whisper_model,
        anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY"),
        instagram_username=os.environ.get("INSTAGRAM_USERNAME"),
        instagram_password=os.environ.get("INSTAGRAM_PASSWORD"),
    )

    try:
        report = agent.analyze(args.url, keep_media_dir=args.keep_media)
    except Exception as exc:  # noqa: BLE001 - выводим понятную ошибку конечному пользователю
        print(
            "Не удалось скачать пост: "
            f"{exc}\n"
            "Instagram часто блокирует анонимные запросы (403/401). Попробуйте "
            "задать INSTAGRAM_USERNAME и INSTAGRAM_PASSWORD в переменных "
            "окружения (см. README.md).",
            file=sys.stderr,
        )
        return 1

    output = json.dumps(report, ensure_ascii=False, indent=2)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
    else:
        print(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
