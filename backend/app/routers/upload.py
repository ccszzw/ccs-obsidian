import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile
from pydantic import BaseModel

from app.config import settings
from app.core.security import get_current_user

router = APIRouter(prefix="/api", tags=["upload"])

MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10MB
MAX_VIDEO_SIZE = 100 * 1024 * 1024  # 100MB
IMAGE_TYPES = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}
VIDEO_TYPES = {"video/mp4": "mp4", "video/quicktime": "mov", "video/webm": "webm"}

UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


class UploadResult(BaseModel):
    url: str
    media_type: str


@router.post("/upload", response_model=UploadResult)
async def upload_file(
    file: UploadFile,
    request: Request,
    user=Depends(get_current_user),
):
    # 判定类型与后缀
    ctype = file.content_type or ""
    ext = IMAGE_TYPES.get(ctype) or VIDEO_TYPES.get(ctype)
    if ext is None:
        raise HTTPException(status_code=400, detail="仅支持 jpg/png/webp 图片与 mp4/mov/webm 视频")
    media_type = "image" if ctype in IMAGE_TYPES else "video"
    max_size = MAX_VIDEO_SIZE if media_type == "video" else MAX_IMAGE_SIZE

    fname = f"{uuid.uuid4().hex}.{ext}"
    dest = UPLOAD_DIR / fname

    # TODO: 配置了 OSS 后替换为对象存储上传
    size = 0
    with dest.open("wb") as f:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > max_size:
                dest.unlink(missing_ok=True)
                raise HTTPException(status_code=413, detail="文件过大")
            f.write(chunk)

    base = str(request.base_url).rstrip("/")
    return UploadResult(url=f"{base}/uploads/{fname}", media_type=media_type)
