from pathlib import Path

from paper_privacy_hub.models import Paper
from paper_privacy_hub.repository import PaperRepository


def test_repository_add_search_and_remove(tmp_path: Path) -> None:
    repo = PaperRepository(tmp_path / "papers.json")
    paper = Paper.create(
        title="Secure Paper Management",
        authors="Alice, Bob",
        year=2026,
        tags="privacy, security",
        abstract="Local-first metadata storage.",
    )

    repo.add(paper)

    assert repo.search("secure")[0].paper_id == paper.paper_id
    assert repo.list(tag="privacy")[0].title == "Secure Paper Management"
    assert repo.remove(paper.paper_id) is True
    assert repo.list() == []


def test_repository_export_csv(tmp_path: Path) -> None:
    repo = PaperRepository(tmp_path / "papers.json")
    repo.add(Paper.create(title="Exportable Paper", authors="Alice", tags="export"))

    target = repo.export(tmp_path / "papers.csv", export_format="csv")

    assert target.exists()
    assert "Exportable Paper" in target.read_text(encoding="utf-8")
