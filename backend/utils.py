# ── utils.py ──────────────────────────────────────────────────────────────────
# Utility/helper functions used across the backend
# Keeps app.py and predict.py clean by centralizing shared logic

import os
from werkzeug.utils import secure_filename   # Safe filename sanitization

# ── ALLOWED FILE TYPES ────────────────────────────────────────────────────────

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_FILE_SIZE_MB   = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024   # 10MB in bytes


# ── FILE VALIDATION ───────────────────────────────────────────────────────────

def allowed_file(filename):
    """
    Check if uploaded filename has an allowed image extension.

    Uses '.' in filename to ensure there is an extension at all,
    then checks it against the allowed set (case-insensitive).

    Args:
        filename (str): original filename from upload

    Returns:
        bool: True if allowed, False otherwise

    Example:
        allowed_file("leaf.JPG")  → True
        allowed_file("doc.pdf")   → False
        allowed_file("noext")     → False
    """
    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def validate_image_request(request):
    """
    Validate an incoming Flask file upload request.

    Checks:
      1. 'image' field exists in request.files
      2. A file was actually selected (not empty filename)
      3. File extension is allowed
      4. File size is within limit

    Args:
        request: Flask request object

    Returns:
        tuple: (file_object, error_message)
               If valid:   (file, None)
               If invalid: (None, "error description")
    """

    # Check field exists
    if "image" not in request.files:
        return None, "No image field in request. Send file as 'image'."

    file = request.files["image"]

    # Check a file was actually chosen
    if file.filename == "":
        return None, "No file selected."

    # Check file extension
    if not allowed_file(file.filename):
        ext = file.filename.rsplit(".", 1)[-1] if "." in file.filename else "none"
        return None, f"File type '.{ext}' not supported. Use: JPG, PNG, WEBP."

    # Check file size
    # Read all bytes first, then reset stream so it can be read again later
    file_bytes = file.read()
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        return None, f"File too large. Maximum size is {MAX_FILE_SIZE_MB}MB."

    # Reset stream position back to start so predict.py can re-read it
    import io
    file._file = io.BytesIO(file_bytes)

    return file_bytes, None   # Return bytes directly (already read above)


# ── RESPONSE HELPERS ──────────────────────────────────────────────────────────

def success_response(data, status=200):
    """
    Build a standardized success JSON response dict.

    Args:
        data (dict): response payload
        status (int): HTTP status code (default 200)

    Returns:
        tuple: (dict, int) for Flask's jsonify
    """
    return {"success": True, **data}, status


def error_response(message, status=400):
    """
    Build a standardized error JSON response dict.

    Args:
        message (str): human-readable error description
        status (int): HTTP status code (default 400)

    Returns:
        tuple: (dict, int) for Flask's jsonify
    """
    return {"success": False, "error": message}, status


# ── ENVIRONMENT HELPERS ───────────────────────────────────────────────────────

def ensure_dirs(*paths):
    """
    Create directories if they don't already exist.
    Accepts multiple paths.

    Args:
        *paths: any number of directory path strings

    Example:
        ensure_dirs("model", "logs", "uploads")
    """
    for path in paths:
        os.makedirs(path, exist_ok=True)