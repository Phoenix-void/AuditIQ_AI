from __future__ import annotations

import os
from typing import Any

from app.config import settings

# Storage bucket configuration
UPLOADS_BUCKET = "uploads"
PUBLIC_ASSETS_BUCKET = "public-assets"

# Allowed file types for uploads
ALLOWED_FILE_EXTENSIONS = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "png": "image/png",
    "jpeg": "image/jpeg",
    "jpg": "image/jpeg",
    "txt": "text/plain",
}

# Maximum file size (20MB)
MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024


def get_storage_config() -> dict[str, Any]:
    """Get the storage configuration for the application."""
    return {
        "supabase_url": settings.supabase_url,
        "supabase_anon_key": settings.supabase_anon_key,
        "supabase_service_role_key": settings.supabase_service_role_key,
        "uploads_bucket": UPLOADS_BUCKET,
        "public_assets_bucket": PUBLIC_ASSETS_BUCKET,
        "allowed_extensions": ALLOWED_FILE_EXTENSIONS,
        "max_file_size_bytes": MAX_FILE_SIZE_BYTES,
    }


def validate_file_type(filename: str, content_type: str) -> bool:
    """Validate that a file type is allowed for upload."""
    ext = os.path.splitext(filename)[1].lower().lstrip(".")
    expected_type = ALLOWED_FILE_EXTENSIONS.get(ext)
    return expected_type is not None and expected_type == content_type


def validate_file_size(size_bytes: int) -> bool:
    """Validate that a file size is within limits."""
    return 0 < size_bytes <= MAX_FILE_SIZE_BYTES
