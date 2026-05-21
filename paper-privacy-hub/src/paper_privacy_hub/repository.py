"""JSON-backed paper repository."""

from __future__ import annotations

import csv
import json
from contextlib import suppress
from pathlib import Path
from tempfile import NamedTemporaryFile

from paper_privacy_hub.config import DEFAULT_DB_PATH
from paper_privacy_hub.models import Paper
from paper_privacy_hub.search import matches
from paper_privacy_hub.security import safe_storage_path, validate_export_format


class PaperRepository:
    """A tiny repository that stores all data in a local JSON file."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> list[Paper]:
        """Load all paper records."""
        if not self.db_path.exists():
            return []

        with self.db_path.open("r", encoding="utf-8") as file:
            raw = json.load(file)
        if not isinstance(raw, list):
            raise ValueError("database must contain a list of papers")
        return [Paper.from_dict(item) for item in raw if isinstance(item, dict)]

    def save(self, papers: list[Paper]) -> None:
        """Save paper records, preferring an atomic replace when available."""
        payload = [paper.to_dict() for paper in papers]
        temp_name = ""
        with NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=self.db_path.parent,
            prefix=f"{self.db_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            json.dump(payload, temp_file, ensure_ascii=False, indent=2)
            temp_file.write("\n")
            temp_name = temp_file.name
        try:
            Path(temp_name).replace(self.db_path)
        except PermissionError:
            with suppress(OSError):
                Path(temp_name).unlink()
            with self.db_path.open("w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
                file.write("\n")

    def add(self, paper: Paper) -> Paper:
        """Add a paper and return it."""
        papers = self.load()
        papers.append(paper)
        self.save(papers)
        return paper

    def list(self, *, tag: str = "") -> list[Paper]:
        """List papers, optionally filtered by tag."""
        papers = self.load()
        if tag:
            return [paper for paper in papers if matches(paper, tags=tag)]
        return papers

    def search(self, query: str, *, tag: str = "") -> list[Paper]:
        """Search papers by text and optional tag."""
        return [paper for paper in self.load() if matches(paper, query=query, tags=tag)]

    def remove(self, paper_id: str) -> bool:
        """Remove a paper by id."""
        papers = self.load()
        remaining = [paper for paper in papers if paper.paper_id != paper_id]
        if len(remaining) == len(papers):
            return False
        self.save(remaining)
        return True

    def export(self, output_path: str | Path, *, export_format: str) -> Path:
        """Export records to JSON or CSV under the requested directory."""
        clean_format = validate_export_format(export_format)
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        papers = self.load()

        if clean_format == "json":
            with target.open("w", encoding="utf-8") as file:
                json.dump([paper.to_dict() for paper in papers], file, ensure_ascii=False, indent=2)
                file.write("\n")
        else:
            with target.open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "paper_id",
                        "title",
                        "authors",
                        "year",
                        "venue",
                        "doi",
                        "url",
                        "tags",
                        "notes",
                    ],
                )
                writer.writeheader()
                for paper in papers:
                    writer.writerow(
                        {
                            "paper_id": paper.paper_id,
                            "title": paper.title,
                            "authors": "; ".join(paper.authors),
                            "year": paper.year or "",
                            "venue": paper.venue,
                            "doi": paper.doi,
                            "url": paper.url,
                            "tags": "; ".join(paper.tags),
                            "notes": paper.notes,
                        }
                    )
        return target


def repository_from_workspace(workspace: Path, db_arg: str | None) -> PaperRepository:
    """Create a repository while keeping custom database paths in the workspace."""
    if not db_arg:
        return PaperRepository()
    return PaperRepository(safe_storage_path(workspace, db_arg))
