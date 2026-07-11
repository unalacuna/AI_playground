import pytest

from instagram_agent.downloader import extract_shortcode


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://www.instagram.com/p/DZhcLq6gMBX/?img_index=1", "DZhcLq6gMBX"),
        ("https://www.instagram.com/reel/CxAbCdEfGhI/", "CxAbCdEfGhI"),
        ("https://instagram.com/reels/CxAbCdEfGhI/", "CxAbCdEfGhI"),
        ("https://instagram.com/tv/AbCdEfGhIjK", "AbCdEfGhIjK"),
        ("instagram.com/p/Short_Code-1/", "Short_Code-1"),
    ],
)
def test_extract_shortcode(url, expected):
    assert extract_shortcode(url) == expected


def test_extract_shortcode_invalid():
    with pytest.raises(ValueError):
        extract_shortcode("https://example.com/not-instagram")
