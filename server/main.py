<<<<<<< HEAD
"""
main.py — IGI FastAPI Backend
Combined app entrypoint for the main GIA parser, mini-reports parser,
and the IGI four-panel report extraction API.

Run from this directory:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
=======
# """
# main.py — IGI FastAPI Backend
# Combined app entrypoint for the main GIA parser and mini-reports parser.
# """

# from __future__ import annotations

# import os
# from pathlib import Path

# from fastapi import FastAPI, Request
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.staticfiles import StaticFiles
# import shutil
# import tempfile
# import uuid

# from extractor import extract_data, extract_images 
# # -------------------------------------------------------------------
# # Base paths and output directories
# # -------------------------------------------------------------------
# BASE_DIR = Path(__file__).resolve().parent
# FILES_DIR = BASE_DIR / "files"
# MINI_REPORTS_DIR = BASE_DIR / "mini-reports-output"
# OUTPUT_ROOT = BASE_DIR / "LBD-output"

# FILES_DIR.mkdir(parents=True, exist_ok=True)
# MINI_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
# OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

# # Ensure the router modules pick up the same directories when they read env vars
# os.environ.setdefault("OUTPUT_DIR", str(FILES_DIR))
# os.environ.setdefault("MINI_REPORTS_DIR", str(MINI_REPORTS_DIR))
# os.environ.setdefault("LBD_OUTPUT_DIR", str(OUTPUT_ROOT))

# # -------------------------------------------------------------------
# # Routers
# # -------------------------------------------------------------------
# from router import router as pdf_router
# from mini_reports import router as mini_reports_router

# # -------------------------------------------------------------------
# # App
# # -------------------------------------------------------------------
# app = FastAPI(title="IGI FastAPI Backend")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=[
#         "https://vm-new-chat-93idu.vusercontent.net",
#         *[origin.strip().rstrip("/") for origin in os.getenv("FRONTEND_ORIGINS", "").split(",") if origin.strip()],
#         "http://localhost:3000",
#         "http://127.0.0.1:3000",
#         "https://igi.org.pe",
#         "https://api.igi.org.pe",
#         "https://www.igi.org.pe",
#         "https://www.api.igi.org.pe",
#     ],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # -------------------------------------------------------------------
# # Static files
# # -------------------------------------------------------------------
# app.mount("/files", StaticFiles(directory=str(FILES_DIR)), name="files")
# app.mount(
#     "/mini-reports",
#     StaticFiles(directory=str(MINI_REPORTS_DIR)),
#     name="mini-reports",
# )
# app.mount("/LBD-output", StaticFiles(directory=OUTPUT_ROOT), name="LBD-output")

# # -------------------------------------------------------------------
# # Upload size limit
# # -------------------------------------------------------------------
# MAX_UPLOAD_BYTES = 100 * 1024 * 1024  # 100 MB


# @app.middleware("http")
# async def limit_upload_size(request: Request, call_next):
#     if request.method in ("POST", "PUT", "PATCH"):
#         content_length = request.headers.get("content-length")

#         if content_length:
#             try:
#                 if int(content_length) > MAX_UPLOAD_BYTES:
#                     return JSONResponse(
#                         status_code=413,
#                         content={"detail": "Request body too large. Maximum is 100 MB."},
#                     )
#             except ValueError:
#                 pass
#         else:
#             received = 0
#             chunks: list[bytes] = []

#             async for chunk in request.stream():
#                 received += len(chunk)
#                 if received > MAX_UPLOAD_BYTES:
#                     return JSONResponse(
#                         status_code=413,
#                         content={"detail": "Request body too large. Maximum is 100 MB."},
#                     )
#                 chunks.append(chunk)

#             body = b"".join(chunks)

#             async def _receive():
#                 return {"type": "http.request", "body": body, "more_body": False}

#             request._receive = _receive  # type: ignore[attr-defined]

#     return await call_next(request)


# # -------------------------------------------------------------------
# # Routers
# # -------------------------------------------------------------------
# app.include_router(pdf_router)
# app.include_router(mini_reports_router)

# # -------------------------------------------------------------------
# # Health check
# # -------------------------------------------------------------------
# @app.get("/")
# def home():
#     return {"message": "IGI FastAPI Backend running"}




# @app.post("/extract-igi-report")
# async def extract_igi_report(file: UploadFile = File(...)):
#     """
#     Upload an IGI 'electronic copy' diamond report PDF.

#     Returns JSON:
#     {
#         "data": { ...parsed report fields... },
#         "images": {
#             "barcode": "output/<report_number>/barcode.png",
#             "qr_code": "output/<report_number>/qr_code.png",
#             "proportions": "output/<report_number>/proportions.png",
#             "clarity_characteristics_full": "...",
#             "color_clarity_chart_full": "..."
#         },
#         "image_urls": {
#             "barcode": "/LBD-output/<report_number>/barcode.png",
#             ...
#         }
#     }
#     """
#     if not file.filename.lower().endswith(".pdf"):
#         raise HTTPException(status_code=400, detail="Only PDF files are supported.")

#     # Save the upload to a temp path first (extraction needs a real file path)
#     tmp_dir = tempfile.mkdtemp(prefix="igi_upload_")
#     tmp_pdf_path = os.path.join(tmp_dir, file.filename)
#     try:
#         with open(tmp_pdf_path, "wb") as f:
#             shutil.copyfileobj(file.file, f)

#         # 1. Parse the report's text fields into JSON
#         data = extract_data(tmp_pdf_path)

#         report_number = data.get("report_number") or f"UNKNOWN_{uuid.uuid4().hex[:8]}"
#         # sanitize for use as a folder name
#         safe_report_number = "".join(
#             c for c in report_number if c.isalnum() or c in ("-", "_")
#         ) or f"UNKNOWN_{uuid.uuid4().hex[:8]}"

#         report_out_dir = os.path.join(OUTPUT_ROOT, safe_report_number)

#         # 2. Extract the 5 named images into output/<report_number>/
#         #    (no embedded/ folder is ever created — see igi_extractor.py)
#         saved_paths = extract_images(tmp_pdf_path, report_out_dir)

#         images_rel = {
#             key: os.path.relpath(path, os.path.dirname(OUTPUT_ROOT))
#             for key, path in saved_paths.items()
#         }
#         image_urls = {
#             key: f"/LBD-output/{safe_report_number}/{os.path.basename(path)}"
#             for key, path in saved_paths.items()
#         }

#         return {
#             "data": data,
#             "report_number": safe_report_number,
#             "images": images_rel,
#             "image_urls": image_urls,
#         }
#     finally:
#         shutil.rmtree(tmp_dir, ignore_errors=True)

"""
main.py — IGI FastAPI Backend
Combined app entrypoint for the main GIA parser and mini-reports parser.
>>>>>>> 15413e227460ac985202feb1d45081753271827e
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
<<<<<<< HEAD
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
=======
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
import shutil
import tempfile
import uuid

try:
    from .extractor import extract_data, extract_images, extract_panel_images
except ImportError:
    from extractor import extract_data, extract_images, extract_panel_images
# -------------------------------------------------------------------
# Base paths and output directories
# -------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
RUNTIME_DIR = Path(os.getenv("RUNTIME_DIR", "/tmp" if os.getenv("VERCEL") else str(BASE_DIR)))
FILES_DIR = RUNTIME_DIR / "files"
MINI_REPORTS_DIR = RUNTIME_DIR / "mini-reports-output"
OUTPUT_ROOT = RUNTIME_DIR / "LBD-output"
>>>>>>> 15413e227460ac985202feb1d45081753271827e

FILES_DIR.mkdir(parents=True, exist_ok=True)
MINI_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
<<<<<<< HEAD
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

=======

# Ensure the router modules pick up the same directories when they read env vars
os.environ.setdefault("OUTPUT_DIR", str(FILES_DIR))
os.environ.setdefault("MINI_REPORTS_DIR", str(MINI_REPORTS_DIR))
os.environ.setdefault("LBD_OUTPUT_DIR", str(OUTPUT_ROOT))

# -------------------------------------------------------------------
# Routers
# -------------------------------------------------------------------
try:
    from .router import router as pdf_router
    from .mini_reports import router as mini_reports_router
except ImportError:
    from router import router as pdf_router
    from mini_reports import router as mini_reports_router
>>>>>>> 15413e227460ac985202feb1d45081753271827e

# -------------------------------------------------------------------
# App
# -------------------------------------------------------------------
app = FastAPI(title="IGI FastAPI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
<<<<<<< HEAD
        # Origins must not contain a trailing slash.
        "https://vm-new-chat-93idu.vusercontent.net",
=======
        "https://vm-new-chat-93idu.vusercontent.net",
        *[origin.strip().rstrip("/") for origin in os.getenv("FRONTEND_ORIGINS", "").split(",") if origin.strip()],
>>>>>>> 15413e227460ac985202feb1d45081753271827e
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://igi.org.pe",
        "https://api.igi.org.pe",
        "https://www.igi.org.pe",
        "https://www.api.igi.org.pe",
<<<<<<< HEAD
=======
        "https://gia-igi-lgd-live-85fb.vercel.app"
>>>>>>> 15413e227460ac985202feb1d45081753271827e
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

<<<<<<< HEAD

=======
>>>>>>> 15413e227460ac985202feb1d45081753271827e
# -------------------------------------------------------------------
# Static files
# -------------------------------------------------------------------
app.mount("/files", StaticFiles(directory=str(FILES_DIR)), name="files")
app.mount(
    "/mini-reports",
    StaticFiles(directory=str(MINI_REPORTS_DIR)),
    name="mini-reports",
)
<<<<<<< HEAD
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

=======
app.mount("/LBD-output", StaticFiles(directory=OUTPUT_ROOT), name="LBD-output")
>>>>>>> 15413e227460ac985202feb1d45081753271827e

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
<<<<<<< HEAD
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
=======
                        content={"detail": "Request body too large. Maximum is 100 MB."},
                    )
            except ValueError:
                pass
        else:
>>>>>>> 15413e227460ac985202feb1d45081753271827e
            received = 0
            chunks: list[bytes] = []

            async for chunk in request.stream():
                received += len(chunk)
                if received > MAX_UPLOAD_BYTES:
                    return JSONResponse(
                        status_code=413,
<<<<<<< HEAD
                        content={
                            "detail": "Request body too large. Maximum is 100 MB."
                        },
=======
                        content={"detail": "Request body too large. Maximum is 100 MB."},
>>>>>>> 15413e227460ac985202feb1d45081753271827e
                    )
                chunks.append(chunk)

            body = b"".join(chunks)

            async def _receive():
<<<<<<< HEAD
                return {
                    "type": "http.request",
                    "body": body,
                    "more_body": False,
                }
=======
                return {"type": "http.request", "body": body, "more_body": False}
>>>>>>> 15413e227460ac985202feb1d45081753271827e

            request._receive = _receive  # type: ignore[attr-defined]

    return await call_next(request)


# -------------------------------------------------------------------
<<<<<<< HEAD
# Register routers exactly once
# -------------------------------------------------------------------
app.include_router(pdf_router)
app.include_router(mini_reports_router)
app.include_router(igi_report_router)

=======
# Routers
# -------------------------------------------------------------------
app.include_router(pdf_router)
app.include_router(mini_reports_router)
>>>>>>> 15413e227460ac985202feb1d45081753271827e

# -------------------------------------------------------------------
# Health check
# -------------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "IGI FastAPI Backend running"}


<<<<<<< HEAD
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
=======
@app.post("/extract-igi-report")
async def extract_igi_report(file: UploadFile = File(...)):
    """
    Upload an IGI 'electronic copy' diamond report PDF.

    Returns JSON:
    {
        "data": { ...parsed report fields... },
        "report_number": "...",
        "images": {
            "barcode": "output/<report_number>/barcode.png",
            "qr_code": "output/<report_number>/qr_code.png",
            "proportions": "output/<report_number>/proportions.png",
            "clarity_characteristics_full": "...",
            "color_clarity_chart_full": "...",
            "page1": "...",   # whole-page panel crops from
            "page2": "...",   # extract_panel_images()
            "page3": "...",
            "page4": "..."
        },
        "image_urls": {
            "barcode": "/LBD-output/<report_number>/barcode.png",
            ...
            "page1": "/LBD-output/<report_number>/page1.png",
            ...
        }
    }
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # Save the upload to a temp path first (extraction needs a real file path)
    tmp_dir = tempfile.mkdtemp(prefix="igi_upload_")
    tmp_pdf_path = os.path.join(tmp_dir, file.filename)
    try:
        with open(tmp_pdf_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        # 1. Parse the report's text fields into JSON
        data = extract_data(tmp_pdf_path)

        report_number = data.get("report_number") or f"UNKNOWN_{uuid.uuid4().hex[:8]}"
        # sanitize for use as a folder name
        safe_report_number = "".join(
            c for c in report_number if c.isalnum() or c in ("-", "_")
        ) or f"UNKNOWN_{uuid.uuid4().hex[:8]}"

        report_out_dir = os.path.join(OUTPUT_ROOT, safe_report_number)

        # 2. Extract the 5 named field-level images into
        #    output/<report_number>/ (no embedded/ folder is ever
        #    created — see extractor.py)
        saved_paths = extract_images(tmp_pdf_path, report_out_dir)

        # 3. Extract the 4 whole-page panel crops (page1..page4) into the
        #    same output/<report_number>/ folder and merge them into the
        #    same response payload as the named images above. Failures
        #    here (e.g. poppler/pdf2image not installed) are non-fatal —
        #    the field-level images and parsed data still come back.
        try:
            panel_paths = extract_panel_images(tmp_pdf_path, report_out_dir)
            saved_paths.update(panel_paths)
        except Exception as exc:
            data.setdefault("_warnings", []).append(
                f"panel image extraction failed: {exc}"
            )

        images_rel = {
            key: os.path.relpath(path, os.path.dirname(OUTPUT_ROOT))
            for key, path in saved_paths.items()
        }
        image_urls = {
            key: f"/LBD-output/{safe_report_number}/{os.path.basename(path)}"
            for key, path in saved_paths.items()
        }

        return {
            "data": data,
            "report_number": safe_report_number,
            "images": images_rel,
            "image_urls": image_urls,
        }
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
>>>>>>> 15413e227460ac985202feb1d45081753271827e
