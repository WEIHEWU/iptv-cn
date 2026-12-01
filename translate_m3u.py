#!/usr/bin/env python3
"""Fetch IPTV sources, keep zho_cn.m3u, and build a 6-category all.m3u."""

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
    ("国内央视/卫视1", "https://live.zbds.top/tv/iptv4.m3u", "cn"),
    ("国内央视/卫视2", "https://live.hacks.tools/tv/iptv4.m3u", "cn"),
]

CATEGORY_ORDER = [
    "央视频道",
    "卫视频道",
    "港澳台",
    "海外中文",
    "澳洲本地",
    "地方及其他",
]

HKMO_REGION_WORDS = ["港澳台", "香港", "台湾", "澳门"]
HKMO_CHANNEL_WORDS = ["凤凰", "tvb", "翡翠", "明珠", "东森", "中天", "民视", "纬来"]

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


def zho_transform(line: str) -> str:
    return GROUP_TITLE_RE.sub(
        lambda match: f'group-title="{translate_group_title(match.group(1))}"',
        line,
    )


def get_group_title(line: str) -> str:
    match = GROUP_TITLE_RE.search(line)
    return match.group(1) if match else ""


def get_channel_name(line: str) -> str:
    return line.split(",", 1)[1] if "," in line else line


def set_group_title(line: str, value: str) -> str:
    """Force a group-title value, inserting it if absent."""
    if GROUP_TITLE_RE.search(line):
        return GROUP_TITLE_RE.sub(lambda _: f'group-title="{value}"', line)
    head, separator, name = line.partition(",")
    if separator:
        return f'{head} group-title="{value}",{name}'
    return f'{line} group-title="{value}"'


def classify_cn(line: str) -> str:
    """Map a domestic channel to one of the fixed categories."""
    group = get_group_title(line).casefold()
    name = get_channel_name(line).casefold()

    if any(word in group or word in name for word in ("央视", "cctv")):
        return "央视频道"
    if "卫视" in group or "卫视" in name:
        return "卫视频道"
    if any(word in group for word in HKMO_REGION_WORDS) or any(
        word in name for word in HKMO_CHANNEL_WORDS
    ):
        return "港澳台"
    return "地方及其他"


def parse_entries(text: str) -> list[tuple[str, str]]:
    """Pair each #EXTINF line with the following stream URL."""
    entries: list[tuple[str, str]] = []
    pending: str | None = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            pending = line
            continue
        if line.startswith("#"):
            continue
        if pending is not None:
            entries.append((pending, line))
            pending = None
    return entries


def main() -> None:
    raw_entries: list[tuple[str, str, str]] = []
    seen_urls: set[str] = set()

    for label, url, mode in SOURCES:
        try:
            text = fetch(url)
        except Exception as exc:
            print(f"[skip] {label} ({url}): {exc}")
            continue

        if mode == "zho":
            translated_text = "".join(
                zho_transform(line) for line in text.splitlines(keepends=True)
            )
            ZHO_OUTPUT.write_text(translated_text, encoding="utf-8")
            print(f"[saved] {ZHO_OUTPUT.name}: {len(translated_text.splitlines())} lines")

        source_entries = parse_entries(text)
        added = 0
        for extinf, stream_url in source_entries:
            if stream_url in seen_urls:
                continue
            seen_urls.add(stream_url)
            raw_entries.append((extinf, stream_url, mode))
            added += 1
        print(f"[ok] {label}: {len(source_entries)} channels, {added} added")

    buckets: dict[str, list[tuple[str, str]]] = {
        category: [] for category in CATEGORY_ORDER
    }
    for extinf, stream_url, mode in raw_entries:
        if mode == "zho":
            category = "海外中文"
        elif mode == "au":
            category = "澳洲本地"
        else:
            category = classify_cn(extinf)
        buckets[category].append((set_group_title(extinf, category), stream_url))

    output = "#EXTM3U\n" + "".join(
        f"{extinf}\n{stream_url}\n"
        for category in CATEGORY_ORDER
        for extinf, stream_url in buckets[category]
    )
    ALL_OUTPUT.write_text(output, encoding="utf-8")
    print(f"[saved] {ALL_OUTPUT.name}: {len(raw_entries)} channels")
    for category in CATEGORY_ORDER:
        print(f"  {category}: {len(buckets[category])}")


if __name__ == "__main__":
    main()
