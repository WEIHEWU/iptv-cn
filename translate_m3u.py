#!/usr/bin/env python3
"""Fetch iptv-org Chinese M3U and translate group-title categories to Chinese."""

import re
import urllib.request
from pathlib import Path

SOURCE_URL = "https://iptv-org.github.io/iptv/languages/zho.m3u"
OUTPUT_FILE = Path(__file__).resolve().parent / "zho_cn.m3u"

GROUP_TITLE_RE = re.compile(r'group-title="([^"]*)"')

CATEGORY_MAP = {
    "General": "综合",
    "News": "新闻",
    "Entertainment": "娱乐",
    "Movies": "电影",
    "Series": "剧集",
    "Music": "音乐",
    "Sports": "体育",
    "Kids": "少儿",
    "Animation": "动漫",
    "Documentary": "纪录片",
    "Education": "教育",
    "Science": "科学",
    "Culture": "文化",
    "Lifestyle": "生活",
    "Business": "财经",
    "Religious": "宗教",
    "Shop": "购物",
    "Travel": "旅游",
    "Weather": "天气",
    "Legislative": "政务",
    "Classic": "经典",
    "Comedy": "喜剧",
    "Cooking": "美食",
    "Family": "家庭",
    "Outdoor": "户外",
    "Auto": "汽车",
    "Public": "公共",
    "Undefined": "其他",
}


def translate_group_title(value: str) -> str:
    """Translate one group-title value; supports semicolon-separated categories."""
    if not value.strip():
        return "其他"
    parts = [part.strip() for part in value.split(";")]
    return ";".join(CATEGORY_MAP.get(part, part) or "其他" for part in parts)


def translate_line(line: str) -> str:
    return GROUP_TITLE_RE.sub(
        lambda match: 'group-title="{}"'.format(
            translate_group_title(match.group(1))
        ),
        line,
    )


def main() -> None:
    request = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "Mozilla/5.0 (compatible; iptv-cn/1.0)"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        content = response.read().decode("utf-8-sig")

    translated = "".join(translate_line(line) for line in content.splitlines(keepends=True))
    OUTPUT_FILE.write_text(translated, encoding="utf-8")
    print(f"Saved {OUTPUT_FILE} ({len(translated.splitlines())} lines)")


if __name__ == "__main__":
    main()
