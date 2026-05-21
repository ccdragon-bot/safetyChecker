"""Search helpers for paper records."""

from __future__ import annotations

from paper_privacy_hub.models import Paper, normalize_list


def haystack(paper: Paper) -> str:
    """Return searchable text for a paper."""
    parts = [
        paper.title,
        " ".join(paper.authors),
        str(paper.year or ""),
        paper.venue,
        paper.doi,
        paper.url,
        paper.abstract,
        " ".join(paper.tags),
        paper.notes,
    ]
    return " ".join(parts).casefold()


def matches(paper: Paper, *, query: str = "", tags: object = None) -> bool:
    """Return whether a paper matches the query and required tags."""
    clean_query = query.strip().casefold()
    if clean_query and clean_query not in haystack(paper):
        return False

    required_tags = {tag.casefold() for tag in normalize_list(tags)}
    paper_tags = {tag.casefold() for tag in paper.tags}
    return required_tags.issubset(paper_tags)
