#!/usr/bin/env python3
"""Fetch IPTV playlists, translate categories, and build a merged all.m3u."""

import re
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ZHO_OUTPUT = BASE_DIR / "zho_cn.m3u"
ALL_OUTPUT = BASE_DIR / "all.m3u"

USER_AGENT = "Mozilla/5.0 (compatible; iptv-cn/1.0)"
TIMEOUT = 20

SOURCES = [
    ("澳洲本地台", "https://iptv-org.github.io/iptv/countries/au.m3u", "au"),
    ("海外中文", "https://iptv-org.github.io/iptv/languages/zho.m3u", "zho"),
    ("国内央视/卫视1", "https://live.zbds.top/tv/iptv4.m3u", "keep"),
    ("国内央视/卫视2", "https://live.hacks.tools/tv/iptv4.m3u", "keep"),
]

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


def fetch(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read().decode("utf-8-sig", errors="replace")


def translate_group_title(value: str) -> str:
    """Translate one group-title value; supports semicolon-separated categories."""
    if not value.strip():
        return "其他"
    parts = [part.strip() for part in value.split(";")]
    return ";".join(CATEGORY_MAP.get(part, part) or "其他" for part in parts)


def zho_transform(line: str, overseas: bool = False) -> str:
    def replace(match: re.Match) -> str:
        translated = translate_group_title(match.group(1))
        if overseas:
            translated = ";".join(f"海外-{part}" for part in translated.split(";"))
        return f'group-title="{translated}"'

    return GROUP_TITLE_RE.sub(replace, line)


def set_group_title(line: str, value: str) -> str:
    """Force a group-title value, inserting it if absent."""
    if GROUP_TITLE_RE.search(line):
        return GROUP_TITLE_RE.sub(lambda _: f'group-title="{value}"', line)
    head, separator, name = line.partition(",")
    if separator:
        return f'{head} group-title="{value}",{name}'
    return f'{line} group-title="{value}"'


def parse_entries(text: str, transform) -> list[tuple[str, str]]:
    """Pair each #EXTINF line with the following stream URL."""
    entries: list[tuple[str, str]] = []
    pending: str | None = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            pending = transform(line)
            continue
        if line.startswith("#"):
            continue
        if pending is not None:
            entries.append((pending, line))
            pending = None
    return entries


def main() -> None:
    entries: list[tuple[str, str]] = []
    seen_urls: set[str] = set()

    for label, url, mode in SOURCES:
        try:
            text = fetch(url)
        except Exception as exc:
            print(f"[skip] {label} ({url}): {exc}")
            continue

        if mode == "au":
            transform = lambda line: set_group_title(line, "澳洲本地")
        elif mode == "zho":
            translated_text = "".join(zho_transform(line) for line in text.splitlines(keepends=True))
            ZHO_OUTPUT.write_text(translated_text, encoding="utf-8")
            print(f"[saved] {ZHO_OUTPUT.name}: {len(translated_text.splitlines())} lines")
            transform = lambda line: zho_transform(line, overseas=True)
        else:
            transform = lambda line: line

        source_entries = parse_entries(text, transform)
        added = 0
        for extinf, stream_url in source_entries:
            if stream_url in seen_urls:
                continue
            seen_urls.add(stream_url)
            entries.append((extinf, stream_url))
            added += 1
        print(f"[ok] {label}: {len(source_entries)} channels, {added} added")

    output = "#EXTM3U\n" + "".join(
        f"{extinf}\n{stream_url}\n" for extinf, stream_url in entries
    )
    ALL_OUTPUT.write_text(output, encoding="utf-8")
    print(f"[saved] {ALL_OUTPUT.name}: {len(entries)} channels, {len(seen_urls)} unique URLs")


if __name__ == "__main__":
    main()
