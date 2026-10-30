"""FastAPI route for extracting the four IGI report panels.

Endpoint:
    POST /extract-igi-report

Multipart fields:
    file: PDF file (required)
    natural_diamond_cleanup: bool (optional; defaults to false)

The optional cleanup is applied ONLY when both conditions are true:
    1. natural_diamond_cleanup is true, and
    2. extract_data() identifies the PDF description as exactly NATURAL DIAMOND.

The normal IGI/Lab-Grown extraction path is otherwise left unchanged.

Place this file beside main.py, extractor.py and blob_storage.py.
"""

from __future__ import annotations

import logging
import os
import re
import shutil
import tempfile
import uuid
from pathlib import Path
from typing import Any

import fitz  # PyMuPDF
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from PIL import Image, ImageDraw

# IMPORTANT:
# Run this project from the folder that contains main.py and extractor.py
# (for example: `uvicorn main:app --reload`). These are sibling modules, so
# use an absolute top-level import. A relative import (`from .extractor`)
# is not valid when the app is loaded as `main:app`.
try:
    from extractor import extract_data, extract_panel_images
except ModuleNotFoundError as exc:
    if exc.name == "extractor":
        raise ModuleNotFoundError(
            "Cannot find extractor.py. Place the file containing "
            "extract_data() and extract_panel_images() in the same directory "
            "as main.py and igi_report_router.py. Check that Windows has not "
            "saved it as extractor.py.txt."
        ) from exc
    raise

# try:
#     from blob_storage import upload_public_blob
# except ImportError:  # pragma: no cover - package import fallback
#     try:
#         from .blob_storage import upload_public_blob
#     except ImportError:  # local-only mode can still serve files from /uploads
#         upload_public_blob = None


logger = logging.getLogger(__name__)
router = APIRouter()

# Keep these fractions in sync with PANEL_SECTIONS in extractor.py.
PANEL_SECTIONS = {
    "page1": (0.000, 0.248),
    "page2": (0.248, 0.501),
    "page3": (0.501, 0.794),
    "page4": (0.794, 1.000),
}

MAX_PDF_BYTES = int(os.getenv("MAX_IGI_PDF_BYTES", str(100 * 1024 * 1024)))
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "uploads"))).resolve()


def _is_natural_diamond(data: dict[str, Any]) -> bool:
    """Use the parsed Description field, not the checkbox, to identify report type."""
    description = str(data.get("description") or "").strip().upper()
    return description == "NATURAL DIAMOND"


def _panel_rect(page: fitz.Page, panel_key: str) -> fitz.Rect:
    """Return a panel crop rectangle in the PDF page's point coordinates."""
    f0, f1 = PANEL_SECTIONS[panel_key]
    return fitz.Rect(
        page.rect.width * f0,
        0,
        page.rect.width * f1,
        page.rect.height,
    )


def _draw_white_pdf_rect_on_panel(
    page: fitz.Page,
    panel_path: str | Path,
    panel_key: str,
    pdf_rect: fitz.Rect,
    *,
    pad_points: float = 0,
    transparent: bool = False,
) -> bool:
    """White out a PDF-space rectangle in an already-rendered panel PNG.

    The conversion uses the actual PNG dimensions, so it works with any DPI
    and does not assume a fixed output pixel size.
    """
    path = Path(panel_path)
    if not path.is_file():
        return False

    crop = _panel_rect(page, panel_key)
    target = fitz.Rect(pdf_rect)
    if pad_points:
        target.x0 -= pad_points
        target.y0 -= pad_points
        target.x1 += pad_points
        target.y1 += pad_points

    target = target & crop
    if target.is_empty or target.width <= 0 or target.height <= 0:
        return False

    with Image.open(path) as source:
        image = source.convert("RGBA")

    scale_x = image.width / crop.width
    scale_y = image.height / crop.height

    box = (
        max(0, int((target.x0 - crop.x0) * scale_x)),
        max(0, int(target.y0 * scale_y)),
        min(image.width, int((target.x1 - crop.x0) * scale_x + 0.999)),
        min(image.height, int(target.y1 * scale_y + 0.999)),
    )

    if box[2] <= box[0] or box[3] <= box[1]:
        return False

    fill = (255, 255, 255, 0) if transparent else (255, 255, 255, 255)
    ImageDraw.Draw(image).rectangle(box, fill=fill)
    image.save(path, format="PNG")
    return True


def _find_panel3_chart_rect(page: fitz.Page) -> fitz.Rect | None:
    """Locate the COLOR + CLARITY grading chart on panel 3.

    IGI's chart has searchable COLOR and CLARITY headings, searchable grade
    labels, and horizontal vector rules. We use those actual page coordinates
    to build a tight rectangle around the chart, rather than blanking a large
    fixed portion of panel 3.
    """
    panel = _panel_rect(page, "page3")

    color_hits = [
        rect
        for rect in page.search_for("COLOR")
        if rect.x0 >= panel.x0
        and rect.x1 <= panel.x1
        and 330 <= rect.y0 <= 410
    ]
    clarity_hits = [
        rect
        for rect in page.search_for("CLARITY")
        if rect.x0 >= panel.x0
        and rect.x1 <= panel.x1
        and 400 <= rect.y0 <= 470
    ]

    if not color_hits or not clarity_hits:
        # Fallback for a Natural Diamond layout whose chart heading is not
        # available as selectable text. These bounds match the chart area in
        # the supplied 603364346.pdf and remain inside panel 3.
        return fitz.Rect(548, 350, min(797, panel.x1), 482) & panel

    color_heading = min(color_hits, key=lambda rect: rect.y0)
    chart_top = color_heading.y0 - 8

    # Use searchable chart text to detect the actual lower edge.
    word_rects: list[fitz.Rect] = []
    for word in page.get_text("words"):
        x0, y0, x1, y1 = word[:4]
        if (
            x0 >= panel.x0
            and x1 <= panel.x1
            and y0 >= chart_top
            and y1 <= 490
        ):
            word_rects.append(fitz.Rect(x0, y0, x1, y1))

    # Include the chart's horizontal vector rules in the horizontal bounds.
    rule_rects: list[fitz.Rect] = []
    for drawing in page.get_drawings():
        rect = fitz.Rect(drawing.get("rect", fitz.Rect()))
        if (
            rect.width > 100
            and rect.height <= 3
            and rect.y0 >= chart_top
            and rect.y0 <= 490
            and rect.x1 >= panel.x0
            and rect.x0 <= panel.x1
        ):
            rule_rects.append(rect)

    bounds = word_rects + rule_rects + clarity_hits
    if not bounds:
        return fitz.Rect(548, 350, min(797, panel.x1), 482) & panel

    chart_left = min(rect.x0 for rect in bounds) - 9
    chart_right = max(rect.x1 for rect in bounds) + 9
    chart_bottom = max(rect.y1 for rect in bounds) + 8

    chart = fitz.Rect(
        max(panel.x0, chart_left),
        chart_top,
        min(panel.x1, chart_right),
        min(490, chart_bottom),
    )
    return chart if chart.width > 0 and chart.height > 0 else None


def _find_panel3_igi_seal_rect(page: fitz.Page) -> fitz.Rect:
    """Find the lower round IGI seal in panel 3 by its square image placement."""
    panel = _panel_rect(page, "page3")
    candidates: list[fitz.Rect] = []

    for image_info in page.get_images(full=True):
        _xref, width, height = image_info[0], image_info[2], image_info[3]
        if not width or not height:
            continue
        ratio = width / height
        if not 0.90 <= ratio <= 1.10:
            continue

        for rect in page.get_image_rects(image_info[0]):
            center_x = (rect.x0 + rect.x1) / 2
            # The lower gold IGI seal is in panel 3, below the grading chart.
            if (
                panel.x0 <= center_x <= panel.x1
                and rect.y0 >= 470
                and rect.y1 <= page.rect.height
                and abs(rect.width - rect.height) <= max(8, rect.width * 0.15)
            ):
                candidates.append(fitz.Rect(rect))

    if candidates:
        # The Natural Diamond certificate seal is the square image in the
        # lower area of panel 3. Pick the largest candidate there.
        return max(candidates, key=lambda rect: rect.width * rect.height)

    # Template fallback based on the supplied Natural Diamond PDF.
    return fitz.Rect(638, 490, 710, 560) & panel


def apply_natural_diamond_cleanup(
    pdf_path: str | Path,
    panel_images: dict[str, str],
) -> dict[str, bool]:
    """Apply the checkbox-controlled Natural Diamond-only panel cleanup.

    Page 1: remove the full ELECTRONIC COPY text using its PDF text bounds.
    Page 3: remove the COLOR/CLARITY chart and the full lower IGI seal.
    The Sample Image Used photograph and the other report panels are kept.
    """
    with fitz.open(pdf_path) as document:
        if len(document) == 0:
            raise ValueError("The uploaded PDF contains no pages.")
        page = document[0]

        results = {"page1_electronic_copy": False, "page3_chart": False, "page3_igi_seal": False}

        page1_path = panel_images.get("page1")
        electronic_copy_hits = page.search_for("ELECTRONIC COPY")
        for rect in electronic_copy_hits:
            if _draw_white_pdf_rect_on_panel(
                page,
                page1_path,
                "page1",
                rect,
                pad_points=1.5,
            ):
                results["page1_electronic_copy"] = True

        page3_path = panel_images.get("page3")
        chart_rect = _find_panel3_chart_rect(page)
        if chart_rect is not None:
            results["page3_chart"] = _draw_white_pdf_rect_on_panel(
                page,
                page3_path,
                "page3",
                chart_rect,
                transparent=True,
            )

        seal_rect = _find_panel3_igi_seal_rect(page)
        results["page3_igi_seal"] = _draw_white_pdf_rect_on_panel(
            page,
            page3_path,
            "page3",
            seal_rect,
            pad_points=4,
            transparent=True,
        )

        return results


def _safe_report_component(value: str | None) -> str:
    """Make a short safe path component from the IGI report number."""
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", value or "").strip("_")
    return cleaned[:80] or "unknown-report"


def _publish_panel_images(
    panel_paths: dict[str, str],
    report_number: str | None,
) -> dict[str, str]:
    """Upload panel PNGs to Vercel Blob, or save locally during development."""
    request_id = uuid.uuid4().hex
    report_component = _safe_report_component(report_number)
    image_urls: dict[str, str] = {}

    blob_token_present = bool(
        os.getenv("BLOB_READ_WRITE_TOKEN") or os.getenv("VERCEL_BLOB_READ_WRITE_TOKEN")
    )

    for key in ("page1", "page2", "page3", "page4"):
        source = Path(panel_paths[key])
        if not source.is_file():
            raise RuntimeError(f"Expected extracted image is missing: {key}")

        image_bytes = source.read_bytes()
        blob_name = f"igi-report-panels/{report_component}/{request_id}/{key}.png"

        if blob_token_present:
            if upload_public_blob is None:
                raise RuntimeError(
                    "Vercel Blob credentials are configured, but blob_storage.py "
                    "could not be imported. Check the backend module path."
                )
            image_urls[key] = upload_public_blob(blob_name, image_bytes, "image/png")
        else:
            # Local development fallback. main.py must mount this same UPLOAD_DIR
            # at /uploads using an absolute directory path.
            relative_path = Path("igi-report-panels") / report_component / request_id / f"{key}.png"
            destination = UPLOAD_DIR / relative_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            image_urls[key] = "/uploads/" + relative_path.as_posix()

    return image_urls


@router.post("/extract-igi-report")
def extract_igi_report(
    file: UploadFile = File(...),
    natural_diamond_cleanup: bool = Form(False),
):
    """Extract report data and the four panel images from an uploaded IGI PDF."""
    filename = file.filename or "uploaded-report.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    try:
        pdf_bytes = file.file.read(MAX_PDF_BYTES + 1)
        if not pdf_bytes:
            raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")
        if len(pdf_bytes) > MAX_PDF_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"PDF is too large. Maximum size is {MAX_PDF_BYTES // (1024 * 1024)} MB.",
            )
        if not pdf_bytes.startswith(b"%PDF-"):
            raise HTTPException(status_code=400, detail="The uploaded file is not a valid PDF.")

        with tempfile.TemporaryDirectory(prefix="igi-report-") as temp_dir:
            temp_root = Path(temp_dir)
            pdf_path = temp_root / "input.pdf"
            output_dir = temp_root / "panels"
            pdf_path.write_bytes(pdf_bytes)

            # Extract structured report data first. The parsed description is
            # the authoritative Natural-vs-Lab-Grown decision.
            try:
                report_data = extract_data(str(pdf_path))
            except Exception as exc:
                logger.exception("IGI report text extraction failed")
                raise HTTPException(
                    status_code=422,
                    detail=f"Could not read report data from this PDF: {exc}",
                ) from exc

            is_natural_diamond = _is_natural_diamond(report_data)
            cleanup_applied = bool(natural_diamond_cleanup and is_natural_diamond)

            try:
                panel_paths = extract_panel_images(str(pdf_path), str(output_dir))
            except Exception as exc:
                logger.exception("IGI panel image extraction failed")
                raise HTTPException(
                    status_code=422,
                    detail=(
                        "Could not extract the four report panels. Check that "
                        "pdf2image and Poppler are installed and available. "
                        f"Details: {exc}"
                    ),
                ) from exc

            required_keys = ("page1", "page2", "page3", "page4")
            missing = [key for key in required_keys if not panel_paths.get(key)]
            if missing:
                raise HTTPException(
                    status_code=500,
                    detail="Panel extraction did not create: " + ", ".join(missing),
                )

            cleanup_details = {
                "page1_electronic_copy": False,
                "page3_chart": False,
                "page3_igi_seal": False,
            }
            if cleanup_applied:
                try:
                    cleanup_details = apply_natural_diamond_cleanup(pdf_path, panel_paths)
                except Exception as exc:
                    logger.exception("Natural Diamond panel cleanup failed")
                    raise HTTPException(
                        status_code=500,
                        detail=f"Natural Diamond cleanup failed: {exc}",
                    ) from exc

            try:
                image_urls = _publish_panel_images(panel_paths, report_data.get("report_number"))
            except Exception as exc:
                logger.exception("Publishing IGI report panel images failed")
                raise HTTPException(
                    status_code=500,
                    detail=f"Could not publish extracted report images: {exc}",
                ) from exc

            page_width = 0.0
            page_height = 0.0
            with fitz.open(pdf_path) as document:
                if len(document):
                    page_width = float(document[0].rect.width)
                    page_height = float(document[0].rect.height)

            report_number = str(report_data.get("report_number") or "")

            # Keep the existing frontend response shape; image values are
            # absolute Blob URLs in Vercel and /uploads URLs in local mode.
            return {
                "success": True,
                "page_width": page_width,
                "page_height": page_height,
                "report_number": report_number,
                "data": report_data,
                "images": image_urls,
                "image_urls": image_urls,
                "is_natural_diamond": is_natural_diamond,
                "natural_diamond_cleanup_requested": bool(natural_diamond_cleanup),
                "natural_diamond_cleanup_applied": cleanup_applied,
                "cleanup_details": cleanup_details,
            }

    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Unexpected error in /extract-igi-report")
        raise HTTPException(status_code=500, detail=f"IGI report extraction failed: {exc}") from exc
    finally:
        try:
            file.file.close()
        except Exception:
            pass
