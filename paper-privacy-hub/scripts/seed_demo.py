"""Seed a small demo database."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from paper_privacy_hub.models import Paper  # noqa: E402
from paper_privacy_hub.repository import PaperRepository  # noqa: E402


def main() -> int:
    """Create demo papers."""
    repo = PaperRepository(ROOT / "data" / "papers.json")
    papers = [
        Paper.create(
            title="Privacy-Preserving Literature Management",
            authors="Li Wei, Chen Yu",
            year=2026,
            venue="Secure Research Systems",
            tags="privacy, local-first, papers",
            abstract="A demo record about managing academic papers without remote upload.",
        ),
        Paper.create(
            title="Auditable Metadata Workflows for Research Teams",
            authors="Alice Zhang, Ming Zhao",
            year=2025,
            venue="Journal of Research Infrastructure",
            tags="metadata, audit, workflow",
            abstract="A demo record about traceable paper metadata and export controls.",
        ),
    ]
    repo.save(papers)
    print(f"Seeded {len(papers)} demo papers into {repo.db_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
