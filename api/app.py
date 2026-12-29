"""Chalice API for Mint Condition grading.

The original `/grade_url/{image_url}` route always returned a stub score of 9.
This module keeps a health route and adds a JSON grading route that uses the
shared model helpers when a checkpoint is available.
"""

from __future__ import annotations

import sys
from io import BytesIO
from pathlib import Path

from chalice import BadRequestError, Chalice, Response

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mintcondition.http import UnsafeURLError, fetch_bytes
from mintcondition.model import ModelNotFoundError, load_model
from mintcondition.predict import predict_image

app = Chalice(app_name="api")
_MODEL = None


def get_model():
    global _MODEL
    if _MODEL is None:
        _MODEL = load_model()
    return _MODEL


@app.route("/")
def index():
    return {"status": "ok", "service": "mintcondition"}


@app.route("/health")
def health():
    try:
        get_model()
        model_status = "loaded"
    except ModelNotFoundError:
        model_status = "missing"
    return {"status": "ok", "model": model_status}


def _grade_image_bytes(image_bytes: bytes) -> dict[str, object]:
    try:
        model = get_model()
    except ModelNotFoundError as exc:
        return {
            "error": "model_missing",
            "message": str(exc),
        }
    grade_index, grade_label, confidence = predict_image(model, BytesIO(image_bytes))
    return {
        "grade_index": grade_index,
        "grade": grade_label,
        "confidence": round(confidence, 2),
    }


@app.route("/grade_url", methods=["GET"])
def grade_url_query():
    request = app.current_request
    params = request.query_params or {}
    image_url = params.get("image_url")
    if not image_url:
        raise BadRequestError("query parameter image_url is required")
    try:
        image_bytes = fetch_bytes(image_url)
    except (UnsafeURLError, Exception) as exc:
        raise BadRequestError(f"could not download image: {exc}") from exc
    result = _grade_image_bytes(image_bytes)
    if result.get("error") == "model_missing":
        return Response(body=result, status_code=503)
    result["url"] = image_url
    return result


@app.route("/grade_url/{image_url}")
def grade_url(image_url):
    """Legacy path route. Prefer GET /grade_url?image_url=... because slashes in URLs break path params."""
    raise BadRequestError(
        "Path-style image URLs are unsupported because encoded slashes are unreliable. "
        "Use GET /grade_url?image_url=<urlencoded image url>."
    )
