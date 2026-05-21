"""Data models for papers."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from uuid import uuid4

from paper_privacy_hub.security import sanitize_text, validate_url, validate_year


def utc_now() -> str:
    """Return a compact UTC timestamp."""
    return datetime.now(tz=UTC).replace(microsecond=0).isoformat()


def normalize_list(value: object) -> list[str]:
    """Normalize comma-separated text or iterables into unique strings."""
    if value is None:
        return []
    if isinstance(value, str):
        raw_items = value.split(",")
    else:
        try:
            raw_items = list(value)  # type: ignore[arg-type]
        except TypeError:
            raw_items = [value]

    items: list[str] = []
    seen: set[str] = set()
    for item in raw_items:
        clean = sanitize_text(item, max_length=120)
        key = clean.casefold()
        if clean and key not in seen:
            seen.add(key)
            items.append(clean)
    return items


@dataclass(slots=True)
class Paper:
    """A normalized paper record."""

    title: str
    authors: list[str] = field(default_factory=list)
    year: int | None = None
    venue: str = ""
    doi: str = ""
    url: str = ""
    abstract: str = ""
    tags: list[str] = field(default_factory=list)
    notes: str = ""
    paper_id: str = field(default_factory=lambda: uuid4().hex[:12])
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)

    @classmethod
    def create(
        cls,
        *,
        title: object,
        authors: object = None,
        year: object = None,
        venue: object = "",
        doi: object = "",
        url: object = "",
        abstract: object = "",
        tags: object = None,
        notes: object = "",
    ) -> Paper:
        """Build a sanitized paper from user input."""
        clean_title = sanitize_text(title, max_length=300)
        if not clean_title:
            raise ValueError("title is required")

        return cls(
            title=clean_title,
            authors=normalize_list(authors),
            year=validate_year(year),
            venue=sanitize_text(venue, max_length=200),
            doi=sanitize_text(doi, max_length=200),
            url=validate_url(url),
            abstract=sanitize_text(abstract),
            tags=normalize_list(tags),
            notes=sanitize_text(notes),
        )

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> Paper:
        """Load a paper record from trusted local JSON."""
        paper = cls.create(
            title=data.get("title", ""),
            authors=data.get("authors"),
            year=data.get("year"),
            venue=data.get("venue", ""),
            doi=data.get("doi", ""),
            url=data.get("url", ""),
            abstract=data.get("abstract", ""),
            tags=data.get("tags"),
            notes=data.get("notes", ""),
        )
        paper.paper_id = sanitize_text(data.get("paper_id", paper.paper_id), max_length=64)
        paper.created_at = sanitize_text(data.get("created_at", paper.created_at), max_length=64)
        paper.updated_at = sanitize_text(data.get("updated_at", paper.updated_at), max_length=64)
        return paper

    def to_dict(self) -> dict[str, object]:
        """Serialize to a JSON-compatible dictionary."""
        return asdict(self)

    def touch(self) -> None:
        """Update the modification timestamp."""
        self.updated_at = utc_now()
