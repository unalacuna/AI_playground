from unittest.mock import MagicMock

from instagram_agent.agent import InstagramContentAgent
from instagram_agent.downloader import MediaItem


def test_analyze_media_image_uses_vision(tmp_path):
    agent = InstagramContentAgent(use_vision=True, use_transcribe=False)
    agent._vision = MagicMock()
    agent._vision.describe_image.return_value = "описание картинки"

    image_path = tmp_path / "img.jpg"
    image_path.write_bytes(b"fake-image-bytes")
    item = MediaItem(type="image", path=image_path, index=0)

    result = agent._analyze_media(item, tmp_path)

    assert result == {
        "type": "image",
        "path": str(image_path),
        "description": "описание картинки",
    }
    agent._vision.describe_image.assert_called_once_with(image_path)


def test_analyze_media_image_without_vision(tmp_path):
    agent = InstagramContentAgent(use_vision=False, use_transcribe=False)
    image_path = tmp_path / "img.jpg"
    image_path.write_bytes(b"fake-image-bytes")
    item = MediaItem(type="image", path=image_path, index=0)

    result = agent._analyze_media(item, tmp_path)

    assert result["description"] is None


def test_analyze_video_uses_vision_and_transcriber(tmp_path, monkeypatch):
    agent = InstagramContentAgent(use_vision=True, use_transcribe=True)
    agent._vision = MagicMock()
    agent._vision.describe_image.return_value = "кадр видео"
    agent._transcriber = MagicMock()
    agent._transcriber.transcribe.return_value = "распознанная речь"

    fake_frames = [(0.0, tmp_path / "frame0.jpg"), (3.0, tmp_path / "frame1.jpg")]
    monkeypatch.setattr("instagram_agent.agent.media.extract_frames", lambda *a, **k: fake_frames)
    monkeypatch.setattr("instagram_agent.agent.media.extract_audio", lambda *a, **k: tmp_path / "audio.wav")

    video_path = tmp_path / "clip.mp4"
    video_path.write_bytes(b"fake-video-bytes")
    item = MediaItem(type="video", path=video_path, index=0)

    result = agent._analyze_media(item, tmp_path)

    assert result["type"] == "video"
    assert result["transcript"] == "распознанная речь"
    assert len(result["frames"]) == 2
    assert result["frames"][0]["description"] == "кадр видео"


def test_analyze_video_handles_missing_audio(tmp_path, monkeypatch):
    agent = InstagramContentAgent(use_vision=False, use_transcribe=True)
    agent._transcriber = MagicMock()

    def _raise(*args, **kwargs):
        raise RuntimeError("no audio stream")

    monkeypatch.setattr("instagram_agent.agent.media.extract_audio", _raise)

    video_path = tmp_path / "clip.mp4"
    video_path.write_bytes(b"fake-video-bytes")
    item = MediaItem(type="video", path=video_path, index=0)

    result = agent._analyze_media(item, tmp_path)

    assert "транскрипция недоступна" in result["transcript"]
