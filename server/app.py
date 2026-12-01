"""찬양 반주기 변환 서버.

악보 사진 한 장을 받아 homr(광학 악보 인식 엔진)로 MusicXML로 바꿔 돌려준다.
올라온 사진과 변환 결과는 응답 직후 지우며, 서버에 보관하지 않는다.
"""

import asyncio
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps

MAX_UPLOAD_BYTES = 15 * 1024 * 1024      # 사진 한 장 최대 15MB
MAX_WAITING = 3                          # 동시에 기다릴 수 있는 변환 요청 수
HOMR_TIMEOUT_SEC = int(os.environ.get("HOMR_TIMEOUT_SEC", "300"))
TARGET_LONG_SIDE = 2200                  # 인식에 알맞은 긴 변 길이(픽셀)
MIN_LONG_SIDE = 1800
MAX_LONG_SIDE = 3600

Image.MAX_IMAGE_PIXELS = 60_000_000      # 비정상적으로 큰 이미지는 거부

WEB_DIR = Path(__file__).resolve().parent.parent / "web"

app = FastAPI(title="찬양 반주기", docs_url=None, redoc_url=None, openapi_url=None)
_convert_lock = asyncio.Lock()
_waiting = 0


def prepare_image(src: Path, dst: Path) -> None:
    """사진 방향을 바로잡고, 인식하기 좋은 크기의 PNG로 저장한다."""
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        long_side = max(im.size)
        scale = 1.0
        if long_side < MIN_LONG_SIDE:
            scale = min(TARGET_LONG_SIDE / long_side, 4.0)
        elif long_side > MAX_LONG_SIDE:
            scale = MAX_LONG_SIDE / long_side
        if scale != 1.0:
            im = im.resize(
                (round(im.width * scale), round(im.height * scale)), Image.LANCZOS
            )
        im.save(dst, "PNG")


def run_homr(page: Path) -> None:
    """homr를 별도 프로세스로 실행한다. 결과는 page 옆에 .musicxml로 생긴다."""
    subprocess.run(
        [sys.executable, "-m", "homr.main", page.name],
        cwd=page.parent,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=HOMR_TIMEOUT_SEC,
        check=False,
    )


@app.get("/api/health")
async def health() -> dict:
    return {"ok": True, "waiting": _waiting}


@app.post("/api/convert")
async def convert(file: UploadFile = File(...)) -> Response:
    global _waiting

    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "사진이 너무 큽니다. 15MB 이하로 올려 주세요.")
    if not data:
        raise HTTPException(400, "빈 파일입니다.")
    if _waiting >= MAX_WAITING:
        raise HTTPException(503, "지금 변환 요청이 많습니다. 잠시 후 다시 시도해 주세요.")

    tmp = Path(tempfile.mkdtemp(prefix="gospel-"))
    _waiting += 1
    try:
        raw = tmp / "upload"
        raw.write_bytes(data)
        page = tmp / "page.png"
        try:
            await asyncio.to_thread(prepare_image, raw, page)
        except Exception:
            raise HTTPException(400, "사진을 열 수 없습니다. JPG나 PNG 사진으로 올려 주세요.")

        async with _convert_lock:
            try:
                await asyncio.to_thread(run_homr, page)
            except subprocess.TimeoutExpired:
                raise HTTPException(504, "변환 시간이 너무 오래 걸렸습니다. 한 페이지만 찍어 다시 시도해 주세요.")

        out = tmp / "page.musicxml"
        if not out.exists() or out.stat().st_size == 0:
            raise HTTPException(
                422,
                "사진에서 악보를 찾지 못했습니다. 밝은 곳에서 정면으로, 악보가 화면에 가득 차게 다시 찍어 주세요.",
            )
        return Response(
            content=out.read_bytes(),
            media_type="application/vnd.recordare.musicxml+xml",
            headers={"Cache-Control": "no-store"},
        )
    finally:
        _waiting -= 1
        shutil.rmtree(tmp, ignore_errors=True)


# 화면(정적 파일)은 API 경로 뒤에 붙인다.
app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
