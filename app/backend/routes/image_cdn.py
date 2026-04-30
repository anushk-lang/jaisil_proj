"""
Image optimization endpoint — serves WebP/AVIF versions of product images.
Converts on-the-fly with Pillow, caches to disk for repeat requests.
"""
import os
import hashlib
import asyncio
from io import BytesIO
from pathlib import Path

import httpx
from PIL import Image
from fastapi import APIRouter, Query, Response
from fastapi.responses import Response as FastResponse

router = APIRouter()

CACHE_DIR = Path("/tmp/img_cache")
CACHE_DIR.mkdir(exist_ok=True)

MAX_DIMENSION = 1920
QUALITY_MAP = {"low": 50, "medium": 75, "high": 85}


def _cache_key(src: str, width: int, fmt: str, quality: int) -> str:
    raw = f"{src}|{width}|{fmt}|{quality}"
    return hashlib.sha256(raw.encode()).hexdigest()


def _content_type(fmt: str) -> str:
    return {"webp": "image/webp", "avif": "image/avif", "jpeg": "image/jpeg", "png": "image/png"}.get(fmt, "image/webp")


def _pillow_format(fmt: str) -> str:
    return {"webp": "WEBP", "avif": "AVIF", "jpeg": "JPEG", "png": "PNG"}.get(fmt, "WEBP")


async def _fetch_image(src: str) -> bytes | None:
    """Fetch image from URL or local public path."""
    if src.startswith("http://") or src.startswith("https://"):
        try:
            async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
                resp = await client.get(src)
                if resp.status_code == 200:
                    return resp.content
        except Exception:
            return None
    else:
        # Local file from frontend/public
        local = Path("/app/frontend/public") / src.lstrip("/")
        if local.is_file():
            return local.read_bytes()
    return None


def _process_image(raw: bytes, width: int, fmt: str, quality: int) -> bytes:
    """Resize + convert image."""
    img = Image.open(BytesIO(raw))

    # Convert RGBA to RGB for JPEG/AVIF if needed
    if img.mode in ("RGBA", "P") and fmt in ("jpeg", "avif"):
        bg = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "P":
            img = img.convert("RGBA")
        bg.paste(img, mask=img.split()[3])
        img = bg
    elif img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")

    # Resize if needed
    w, h = img.size
    if width and width < w:
        ratio = width / w
        new_h = int(h * ratio)
        img = img.resize((width, new_h), Image.LANCZOS)

    # Cap at max dimension
    w, h = img.size
    if max(w, h) > MAX_DIMENSION:
        ratio = MAX_DIMENSION / max(w, h)
        img = img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)

    buf = BytesIO()
    save_kwargs = {"quality": quality, "optimize": True}
    if fmt == "webp":
        save_kwargs["method"] = 4
    img.save(buf, format=_pillow_format(fmt), **save_kwargs)
    return buf.getvalue()


@router.get("/img")
async def optimize_image(
    src: str = Query(..., description="Image URL or local path (e.g. /product-images/ABC.png)"),
    w: int = Query(0, ge=0, le=MAX_DIMENSION, description="Target width (0 = original)"),
    fmt: str = Query("webp", description="Output format: webp, avif, jpeg, png"),
    q: str = Query("medium", description="Quality: low, medium, high"),
):
    quality = QUALITY_MAP.get(q, 75)
    key = _cache_key(src, w, fmt, quality)
    cache_path = CACHE_DIR / f"{key}.{fmt}"

    # Serve from cache
    if cache_path.exists():
        data = cache_path.read_bytes()
        return Response(
            content=data,
            media_type=_content_type(fmt),
            headers={
                "Cache-Control": "public, max-age=2592000, immutable",
                "X-Image-Cache": "HIT",
            },
        )

    # Fetch original
    raw = await _fetch_image(src)
    if not raw:
        return Response(status_code=404, content="Image not found")

    # Process in thread pool to not block event loop
    loop = asyncio.get_event_loop()
    try:
        data = await loop.run_in_executor(None, _process_image, raw, w, fmt, quality)
    except Exception as e:
        return Response(status_code=500, content=f"Processing error: {str(e)}")

    # Cache to disk
    try:
        cache_path.write_bytes(data)
    except Exception:
        pass

    return Response(
        content=data,
        media_type=_content_type(fmt),
        headers={
            "Cache-Control": "public, max-age=2592000, immutable",
            "X-Image-Cache": "MISS",
        },
    )
