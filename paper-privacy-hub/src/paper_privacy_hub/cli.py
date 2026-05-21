"""Command line interface for Paper Privacy Hub."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from paper_privacy_hub.models import Paper
from paper_privacy_hub.repository import repository_from_workspace
from paper_privacy_hub.security import SecurityError, safe_storage_path


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser."""
    parser = argparse.ArgumentParser(
        prog="paperhub",
        description="Local-first paper integration and management platform.",
    )
    parser.add_argument("--db", help="Database path, limited to the current workspace.")

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a paper record.")
    add_parser.add_argument("--title", required=True)
    add_parser.add_argument("--authors", default="")
    add_parser.add_argument("--year", default="")
    add_parser.add_argument("--venue", default="")
    add_parser.add_argument("--doi", default="")
    add_parser.add_argument("--url", default="")
    add_parser.add_argument("--abstract", default="")
    add_parser.add_argument("--tags", default="")
    add_parser.add_argument("--notes", default="")

    list_parser = subparsers.add_parser("list", help="List papers.")
    list_parser.add_argument("--tag", default="")

    search_parser = subparsers.add_parser("search", help="Search papers.")
    search_parser.add_argument("query")
    search_parser.add_argument("--tag", default="")

    remove_parser = subparsers.add_parser("remove", help="Remove a paper by id.")
    remove_parser.add_argument("paper_id")

    export_parser = subparsers.add_parser("export", help="Export papers to JSON or CSV.")
    export_parser.add_argument("--format", choices=["json", "csv"], default="json")
    export_parser.add_argument("--output", required=True)

    return parser


def print_papers(papers: list[Paper]) -> None:
    """Print a compact table."""
    if not papers:
        print("No papers found.")
        return

    header = f"{'ID':<12}  {'YEAR':<4}  {'TITLE':<42}  TAGS"
    print(header)
    print("-" * len(header))
    for paper in papers:
        title = (paper.title[:39] + "...") if len(paper.title) > 42 else paper.title
        year = str(paper.year or "")
        tags = ", ".join(paper.tags)
        print(f"{paper.paper_id:<12}  {year:<4}  {title:<42}  {tags}")


def main(argv: list[str] | None = None) -> int:
    """Run the CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        repo = repository_from_workspace(Path.cwd(), args.db)

        if args.command == "add":
            paper = Paper.create(
                title=args.title,
                authors=args.authors,
                year=args.year,
                venue=args.venue,
                doi=args.doi,
                url=args.url,
                abstract=args.abstract,
                tags=args.tags,
                notes=args.notes,
            )
            repo.add(paper)
            print(f"Added paper {paper.paper_id}: {paper.title}")
            return 0

        if args.command == "list":
            print_papers(repo.list(tag=args.tag))
            return 0

        if args.command == "search":
            print_papers(repo.search(args.query, tag=args.tag))
            return 0

        if args.command == "remove":
            removed = repo.remove(args.paper_id)
            print("Removed." if removed else "Paper not found.")
            return 0 if removed else 1

        if args.command == "export":
            target = repo.export(safe_storage_path(Path.cwd(), args.output), export_format=args.format)
            print(f"Exported to {target}")
            return 0

    except (SecurityError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    parser.print_help()
    return 1
