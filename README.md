# Vaibhav Downloader Web App

A clean FastAPI + HTML/CSS/JS downloader interface.

## Run on Windows

1. Install Python 3.11+.
2. Install FFmpeg and make sure `ffmpeg` is available in PATH.
3. Double-click `run.bat`.
4. Open http://127.0.0.1:8000

## Supported public URLs

The UI detects common platforms such as YouTube, TikTok, Instagram, Facebook, X/Twitter, Reddit, Vimeo, Twitch and Pinterest. Actual support depends on the current yt-dlp extractor and the platform's access rules.

## Important

No downloader can guarantee every platform will work forever. Platforms can change their site, require login, block automated requests, or restrict content. This starter app intentionally does not bypass authentication, DRM, paywalls, or access controls.

Use it only for content you are allowed to download.
