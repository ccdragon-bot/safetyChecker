"""Small security helpers used by the CLI and local web app."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

MAX_FIELD_LENGTH = 5_000
MAX_FORM_BYTES = 65_536
SAFE_EXPORT_FORMATS = {"csv", "json"}


class SecurityError(ValueError):
    """Raised when user input violates the platform safety policy."""


def sanitize_text(value: object, *, max_length: int = MAX_FIELD_LENGTH) -> str:
    """Return a bounded, display-safe string without null bytes."""
    text = "" if value is None else str(value)
    text = text.replace("\x00", "")
    text = "".join(ch for ch in text if ch == "\n" or ch == "\t" or ord(ch) >= 32)
    return text.strip()[:max_length]


def validate_year(value: object | None) -> int | None:
    """Validate publication years while allowing unknown years."""
    if value in (None, ""):
        return None
    try:
        year = int(value)
    except (TypeError, ValueError) as exc:
        raise SecurityError("year must be a number") from exc

    upper_bound = datetime.now(tz=UTC).year + 1
    if year < 1400 or year > upper_bound:
        raise SecurityError(f"year must be between 1400 and {upper_bound}")
    return year


def validate_url(value: object | None) -> str:
    """Allow only http(s) URLs and empty values."""
    url = sanitize_text(value)
    if not url:
        return ""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise SecurityError("url must start with http:// or https://")
    return url


def safe_storage_path(base_dir: Path, requested_path: str | Path) -> Path:
    """Resolve a path and require it to stay inside base_dir."""
    base = base_dir.resolve()
    requested = Path(requested_path)
    target = requested.resolve() if requested.is_absolute() else (base / requested).resolve()
    if target != base and base not in target.parents:
        raise SecurityError(f"path escapes storage directory: {requested_path}")
    return target


def validate_export_format(value: str) -> str:
    """Validate export format names."""
    export_format = sanitize_text(value).lower()
    if export_format not in SAFE_EXPORT_FORMATS:
        allowed = ", ".join(sorted(SAFE_EXPORT_FORMATS))
        raise SecurityError(f"export format must be one of: {allowed}")
    return export_format


def ensure_local_bind(host: str) -> str:
    """Require the demo web server to bind to a loopback address."""
    clean_host = sanitize_text(host)
    if clean_host not in {"127.0.0.1", "localhost", "::1"}:
        raise SecurityError("web server only supports local loopback hosts")
    return clean_host
