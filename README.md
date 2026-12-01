# iptv-cn

面向澳洲及海外用户的免费公开 IPTV 聚合源。GitHub Actions 每天 UTC 02:00 自动拉取 4 个公开上游源，按播放 URL 去重，并整理为固定中文大类；同时保留细分中文分类的海外中文源。

## 订阅直链

聚合源（推荐，包含所有分类）：

```text
https://raw.githubusercontent.com/WEIHEWU/iptv-cn/main/all.m3u
```

仅海外中文源（细分中文分类）：

```text
https://raw.githubusercontent.com/WEIHEWU/iptv-cn/main/zho_cn.m3u
```

## 聚合源分类

`all.m3u` 固定按以下顺序分组，播放器左侧只显示 6 个大类：

1. 央视频道
2. 卫视频道
3. 港澳台
4. 海外中文
5. 澳洲本地
6. 地方及其他

## 上游数据源致谢

1. [iptv-org 澳洲源](https://github.com/iptv-org/iptv)：<https://iptv-org.github.io/iptv/countries/au.m3u>
2. [iptv-org 中文源](https://github.com/iptv-org/iptv)：<https://iptv-org.github.io/iptv/languages/zho.m3u>
3. [vbskycn/iptv](https://github.com/vbskycn/iptv)：<https://live.zbds.top/tv/iptv4.m3u>
4. [hacks.tools](https://live.hacks.tools/tv/iptv4.m3u)：<https://live.hacks.tools/tv/iptv4.m3u>

## 使用说明

复制上方直链，填入 TiviMate、Kodi、IINA、VLC、PotPlayer 等支持 M3U 的播放器的「添加播放列表 / 打开网络流」即可。

## 免责声明

所有直播流均来自互联网公开项目，本项目仅做自动聚合与分类整理，不托管任何视频流。
