# Vaibhav Downloader — GitHub + Render

## 1. Upload to GitHub

Create a new GitHub repository, then upload the contents of this folder.

Do NOT upload:
- `.venv`
- `downloads/`
- secrets/API keys

## 2. Deploy on Render

1. Sign in to Render.
2. Choose **New → Blueprint** or **New → Web Service**.
3. Connect the GitHub repository.
4. If using Blueprint, Render will read `render.yaml`.
5. If using Web Service with Docker, select **Docker** as the runtime.
6. Deploy.

Render will build the Docker image, install FFmpeg and Python dependencies, and start FastAPI.

## 3. URL

After deployment Render gives you an HTTPS address similar to:

https://your-service-name.onrender.com

Open that URL from:
- Android
- iPhone
- Windows
- Mac
- Tablet

No Python installation is needed on the user's device.

## Important production notes

- Render's filesystem should be treated as temporary/ephemeral for this starter project. Do not use it as permanent media storage.
- For a public downloader, add authentication, rate limits, download-size/concurrency limits, automatic cleanup, and a persistent/object-storage solution before opening it to many users.
- Platform support can change when third-party sites change their access rules. No downloader can guarantee every URL will always work.
- This project does not bypass DRM, paywalls, or access controls. Use it for content you are allowed to download.

## Local Docker test

```bash
docker build -t vaibhav-downloader .
docker run -p 8000:8000 vaibhav-downloader
```

Then open:

http://127.0.0.1:8000
