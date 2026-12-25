from pathlib import Path
import asyncio
import re
import shutil
import subprocess
import uuid
from typing import Optional

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE = Path(__file__).resolve().parent
DOWNLOADS = BASE / "downloads"
DOWNLOADS.mkdir(exist_ok=True)

app = FastAPI(title="Vaibhav Downloader")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

jobs = {}

class DownloadRequest(BaseModel):
    url: str
    format: str = "mp4"
    quality: str = "best"

def safe_name(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*]+', "_", name).strip()
    return name[:180] or "download"

def detect_platform(url: str) -> str:
    u = url.lower()
    checks = [
        ("YouTube", ["youtube.com", "youtu.be"]),
        ("TikTok", ["tiktok.com"]),
        ("Instagram", ["instagram.com"]),
        ("Facebook", ["facebook.com", "fb.watch"]),
        ("X / Twitter", ["x.com", "twitter.com"]),
        ("Reddit", ["reddit.com", "redd.it"]),
        ("Vimeo", ["vimeo.com"]),
        ("Twitch", ["twitch.tv"]),
        ("Pinterest", ["pinterest.com", "pin.it"]),
    ]
    for name, domains in checks:
        if any(d in u for d in domains):
            return name
    return "Auto detected"

def yt_dlp_available():
    return shutil.which("yt-dlp") or shutil.which("python")

def build_command(job_id: str, req: DownloadRequest, output_dir: Path):
    # Prefer the installed yt-dlp executable; otherwise use the current Python interpreter.
    exe = shutil.which("yt-dlp")
    if exe:
        cmd = [exe]
    else:
        cmd = [shutil.which("python") or "python", "-m", "yt_dlp"]

    # Public-content downloader. Authentication/cookies are intentionally not automated.
    if req.format == "mp3":
        cmd += ["-x", "--audio-format", "mp3"]
    else:
        if req.quality == "4k":
            fmt = "bv*[height<=2160]+ba/b[height<=2160]/best"
        elif req.quality == "1080p":
            fmt = "bv*[height<=1080]+ba/b[height<=1080]/best"
        elif req.quality == "720p":
            fmt = "bv*[height<=720]+ba/b[height<=720]/best"
        else:
            fmt = "bv*+ba/best"
        cmd += ["-f", fmt, "--merge-output-format", "mp4"]

    cmd += [
        "--newline",
        "--no-playlist",
        "--restrict-filenames",
        "-o", str(output_dir / "%(title)s [%(id)s].%(ext)s"),
        req.url
    ]
    return cmd

async def run_download(job_id: str, req: DownloadRequest):
    job = jobs[job_id]
    output_dir = DOWNLOADS / job_id
    output_dir.mkdir(parents=True, exist_ok=True)
    job["status"] = "downloading"
    job["platform"] = detect_platform(req.url)

    try:
        cmd = build_command(job_id, req, output_dir)
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT
        )

        lines = []
        while True:
            line = await process.stdout.readline()
            if not line:
                break
            text = line.decode(errors="ignore").strip()
            if text:
                lines.append(text)
                job["message"] = text[-300:]
                m = re.search(r"(\d+(?:\.\d+)?)%", text)
                if m:
                    job["progress"] = float(m.group(1))

        rc = await process.wait()
        if rc != 0:
            job["status"] = "error"
            job["error"] = (lines[-1] if lines else "Download failed")
            return

        outputs = [p for p in output_dir.iterdir() if p.is_file()]
        if not outputs:
            raise RuntimeError("Download finished but no output file was found.")

        job["progress"] = 100
        job["status"] = "completed"
        job["file"] = str(outputs[0].relative_to(BASE)).replace("\\", "/")
        job["filename"] = outputs[0].name

    except Exception as e:
        job["status"] = "error"
        job["error"] = str(e)

@app.get("/healthz")
async def healthz():
    return {"status": "ok", "service": "vaibhav-downloader"}

@app.get("/")
async def home():
    return FileResponse(BASE / "static" / "index.html")

@app.post("/api/download")
async def create_download(req: DownloadRequest, background_tasks: BackgroundTasks):
    if not req.url.strip().startswith(("http://", "https://")):
        raise HTTPException(400, "Please enter a valid http/https URL.")
    job_id = uuid.uuid4().hex[:10]
    jobs[job_id] = {
        "id": job_id,
        "url": req.url,
        "platform": detect_platform(req.url),
        "status": "queued",
        "progress": 0,
        "message": "Queued",
    }
    background_tasks.add_task(run_download, job_id, req)
    return jobs[job_id]

@app.get("/api/jobs")
async def list_jobs():
    return list(reversed(list(jobs.values())))

@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found")
    return jobs[job_id]

@app.get("/api/files/{job_id}")
async def get_file(job_id: str):
    job = jobs.get(job_id)
    if not job or job.get("status") != "completed":
        raise HTTPException(404, "File not ready")
    path = BASE / job["file"]
    if not path.exists():
        raise HTTPException(404, "File no longer exists")
    return FileResponse(path, filename=job.get("filename", path.name), media_type="application/octet-stream")
