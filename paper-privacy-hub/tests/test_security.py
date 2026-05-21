from pathlib import Path

import pytest

from paper_privacy_hub.security import (
    SecurityError,
    safe_storage_path,
    sanitize_text,
    validate_url,
    validate_year,
)


def test_sanitize_text_removes_null_bytes() -> None:
    assert sanitize_text(" hello\x00\nworld ") == "hello\nworld"


def test_safe_storage_path_blocks_escape(tmp_path: Path) -> None:
    with pytest.raises(SecurityError):
        safe_storage_path(tmp_path, "../outside.json")


def test_validate_url_allows_only_http_urls() -> None:
    assert validate_url("https://example.org/paper") == "https://example.org/paper"
    with pytest.raises(SecurityError):
        validate_url("javascript:alert(1)")


def test_validate_year_bounds() -> None:
    assert validate_year("2026") == 2026
    with pytest.raises(SecurityError):
        validate_year("9999")
