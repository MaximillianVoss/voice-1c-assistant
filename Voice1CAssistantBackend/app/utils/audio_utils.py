from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

AUDIO_SUFFIXES = {
    "audio/webm": ".webm",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
    "audio/mpeg": ".mp3",
    "audio/mp4": ".m4a",
    "audio/ogg": ".ogg",
}


def resolve_audio_suffix(filename: str | None, content_type: str | None) -> str:
    if filename and "." in filename:
        return Path(filename).suffix or ".webm"
    if content_type:
        return AUDIO_SUFFIXES.get(content_type, ".webm")
    return ".webm"


async def save_upload_to_disk(upload: UploadFile, upload_dir: Path) -> Path:
    upload_dir.mkdir(parents=True, exist_ok=True)
    target_path = upload_dir / f"{uuid4().hex}{resolve_audio_suffix(upload.filename, upload.content_type)}"
    content = await upload.read()
    if not content:
        raise ValueError("Audio file is empty.")
    target_path.write_bytes(content)
    await upload.close()
    return target_path


def remove_file_safely(path: Path | None) -> None:
    if path and path.exists():
        path.unlink(missing_ok=True)
