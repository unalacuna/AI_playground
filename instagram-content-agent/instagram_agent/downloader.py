"""Скачивание публичного поста/reel Instagram через instaloader.

Внимание: автоматизированный сбор данных с Instagram нарушает Условия
использования сервиса (см. README.md, раздел "Правовые риски"). Используйте
только для собственного контента или контента, на анализ которого у вас есть
явное разрешение правообладателя.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

import instaloader

_SHORTCODE_RE = re.compile(r"instagram\.com/(?:p|reel|reels|tv)/([^/?#]+)")


def extract_shortcode(url: str) -> str:
    """Извлекает shortcode поста из ссылки Instagram."""
    match = _SHORTCODE_RE.search(url)
    if not match:
        raise ValueError(f"Не удалось извлечь shortcode из URL: {url}")
    return match.group(1)


@dataclass
class Comment:
    author: str
    text: str
    likes: int = 0


@dataclass
class MediaItem:
    type: str  # "image" или "video"
    path: Path
    index: int


@dataclass
class PostContent:
    url: str
    shortcode: str
    owner: str
    caption: str
    likes: int
    comment_count: int
    comments: List[Comment] = field(default_factory=list)
    media: List[MediaItem] = field(default_factory=list)


def _build_loader(username: Optional[str], password: Optional[str]) -> instaloader.Instaloader:
    loader = instaloader.Instaloader(
        download_videos=True,
        download_video_thumbnails=False,
        download_geotags=False,
        download_comments=False,
        save_metadata=False,
        post_metadata_txt_pattern="",
        quiet=True,
    )
    if username and password:
        session_file = Path.home() / f".instaloader-session-{username}"
        try:
            loader.load_session_from_file(username, str(session_file))
        except FileNotFoundError:
            loader.login(username, password)
            loader.save_session_to_file(str(session_file))
    return loader


def _collect_media(target: Path) -> List[MediaItem]:
    files = sorted(
        (p for p in target.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".mp4"}),
        key=lambda p: p.name,
    )
    media = []
    for idx, path in enumerate(files):
        media_type = "video" if path.suffix.lower() == ".mp4" else "image"
        media.append(MediaItem(type=media_type, path=path, index=idx))
    return media


def download_post(
    url: str,
    download_dir: str,
    username: Optional[str] = None,
    password: Optional[str] = None,
    max_comments: int = 20,
) -> PostContent:
    """Скачивает пост/reel и возвращает его содержимое (подпись, медиа, комментарии)."""
    shortcode = extract_shortcode(url)
    loader = _build_loader(username, password)

    post = instaloader.Post.from_shortcode(loader.context, shortcode)

    target = Path(download_dir)
    target.mkdir(parents=True, exist_ok=True)
    loader.download_post(post, target=target)

    comments: List[Comment] = []
    try:
        for idx, comment in enumerate(post.get_comments()):
            if idx >= max_comments:
                break
            comments.append(
                Comment(
                    author=comment.owner.username,
                    text=comment.text,
                    likes=getattr(comment, "likes_count", 0) or 0,
                )
            )
    except Exception:
        # Комментарии не критичны для основной задачи агента.
        pass

    return PostContent(
        url=url,
        shortcode=shortcode,
        owner=post.owner_username,
        caption=post.caption or "",
        likes=post.likes,
        comment_count=post.comments,
        comments=comments,
        media=_collect_media(target),
    )
