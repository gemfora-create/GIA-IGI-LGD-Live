"""
main.py — IGI FastAPI Backend
Combined app entrypoint for the main GIA parser, mini-reports parser,
and the IGI four-panel report extraction API.

Run from this directory:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles


# -------------------------------------------------------------------
# Base paths and output directories
# IMPORTANT: Set these BEFORE importing routers. Some router modules
# read their output directory environment variables at import time.
# -------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent

FILES_DIR = BASE_DIR / "files"
MINI_REPORTS_DIR = BASE_DIR / "mini-reports-output"
OUTPUT_ROOT = BASE_DIR / "LBD-output"  # Legacy output mount; retained.

# The IGI report route saves local panel images under this directory when
# Vercel Blob is not configured. It returns URLs beginning with /uploads/.
UPLOADS_DIR = Path(
    os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads"))
).expanduser().resolve()

FILES_DIR.mkdir(parents=True, exist_ok=True)
MINI_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

# Ensure all routers use the same configured output locations.
os.environ.setdefault("OUTPUT_DIR", str(FILES_DIR))
os.environ.setdefault("MINI_REPORTS_DIR", str(MINI_REPORTS_DIR))
os.environ.setdefault("LBD_OUTPUT_DIR", str(OUTPUT_ROOT))
os.environ.setdefault("UPLOAD_DIR", str(UPLOADS_DIR))


# -------------------------------------------------------------------
# Router imports
# Import AFTER environment variables and directories are initialized.
# -------------------------------------------------------------------
from router import router as pdf_router  # noqa: E402
from mini_reports import router as mini_reports_router  # noqa: E402
from igi_report_router import router as igi_report_router  # noqa: E402


# -------------------------------------------------------------------
# App
# -------------------------------------------------------------------
app = FastAPI(title="IGI FastAPI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        # Origins must not contain a trailing slash.
        "https://vm-new-chat-93idu.vusercontent.net",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://igi.org.pe",
        "https://api.igi.org.pe",
        "https://www.igi.org.pe",
        "https://www.api.igi.org.pe",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------------------------------------------------
# Static files
# -------------------------------------------------------------------
app.mount("/files", StaticFiles(directory=str(FILES_DIR)), name="files")
app.mount(
    "/mini-reports",
    StaticFiles(directory=str(MINI_REPORTS_DIR)),
    name="mini-reports",
)
app.mount(
    "/LBD-output",
    StaticFiles(directory=str(OUTPUT_ROOT)),
    name="LBD-output",
)

# CRITICAL FIX FOR THE PANEL-IMAGE 404:
# igi_report_router.py saves local panel PNGs into UPLOADS_DIR and returns
# URLs such as /uploads/igi-report-panels/<report>/<request-id>/page1.png.
# Mount this exact same absolute directory at /uploads.
app.mount(
    "/uploads",
    StaticFiles(directory=str(UPLOADS_DIR)),
    name="uploads",
)


# -------------------------------------------------------------------
# Upload size limit
# -------------------------------------------------------------------
MAX_UPLOAD_BYTES = 100 * 1024 * 1024  # 100 MB


@app.middleware("http")
async def limit_upload_size(request: Request, call_next):
    if request.method in ("POST", "PUT", "PATCH"):
        content_length = request.headers.get("content-length")

        if content_length:
            try:
                if int(content_length) > MAX_UPLOAD_BYTES:
                    return JSONResponse(
                        status_code=413,
                        content={
                            "detail": "Request body too large. Maximum is 100 MB."
                        },
                    )
            except ValueError:
                # Let the endpoint/parser handle malformed Content-Length.
                pass
        else:
            # If Content-Length is absent, buffer the body once while
            # enforcing the same limit, then make it available downstream.
            received = 0
            chunks: list[bytes] = []

            async for chunk in request.stream():
                received += len(chunk)
                if received > MAX_UPLOAD_BYTES:
                    return JSONResponse(
                        status_code=413,
                        content={
                            "detail": "Request body too large. Maximum is 100 MB."
                        },
                    )
                chunks.append(chunk)

            body = b"".join(chunks)

            async def _receive():
                return {
                    "type": "http.request",
                    "body": body,
                    "more_body": False,
                }

            request._receive = _receive  # type: ignore[attr-defined]

    return await call_next(request)


# -------------------------------------------------------------------
# Register routers exactly once
# -------------------------------------------------------------------
app.include_router(pdf_router)
app.include_router(mini_reports_router)
app.include_router(igi_report_router)


# -------------------------------------------------------------------
# Health check
# -------------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "IGI FastAPI Backend running"}


@app.get("/health")
def health():
    return {
        "status": "ok",
        "uploads_directory": str(UPLOADS_DIR),
        "uploads_directory_exists": UPLOADS_DIR.is_dir(),
    }


# NOTE:
# Do not add another @app.post("/extract-igi-report") handler here.
# The endpoint is defined in igi_report_router.py. Keeping a second copy
# can cause duplicate route registrations and bypass the checkbox logic.
