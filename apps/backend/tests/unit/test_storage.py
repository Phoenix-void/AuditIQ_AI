from app.storage import (
    MAX_FILE_SIZE_BYTES,
    UPLOADS_BUCKET,
    validate_file_size,
    validate_file_type,
)


def test_storage_config_defaults() -> None:
    from app.storage import get_storage_config

    config = get_storage_config()
    assert config["uploads_bucket"] == UPLOADS_BUCKET
    assert "allowed_extensions" in config
    assert config["max_file_size_bytes"] == MAX_FILE_SIZE_BYTES


def test_validate_file_type() -> None:
    assert validate_file_type("document.pdf", "application/pdf") is True
    assert validate_file_type("spreadsheet.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet") is True
    assert validate_file_type("image.png", "image/png") is True
    assert validate_file_type("document.txt", "text/plain") is True
    # Invalid type
    assert validate_file_type("script.exe", "application/x-msdownload") is False
    assert validate_file_type("document.pdf", "image/png") is False


def test_validate_file_size() -> None:
    assert validate_file_size(1024) is True
    assert validate_file_size(MAX_FILE_SIZE_BYTES) is True
    # Too large
    assert validate_file_size(MAX_FILE_SIZE_BYTES + 1) is False
    # Zero or negative
    assert validate_file_size(0) is False
    assert validate_file_size(-1) is False
