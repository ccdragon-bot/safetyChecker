# Architecture

Paper Privacy Hub is intentionally small and local-first. It is shaped like a complete product, but every moving part is easy to audit.

## Components

- `paper_privacy_hub.models`: validates and normalizes paper records.
- `paper_privacy_hub.repository`: stores records in a local JSON file and exports JSON/CSV.
- `paper_privacy_hub.search`: performs simple full-text matching across titles, authors, venues, abstracts, tags, and notes.
- `paper_privacy_hub.security`: centralizes input limits, URL validation, path confinement, export format validation, and loopback-only web binding.
- `paper_privacy_hub.cli`: provides batch-friendly paper management commands.
- `paper_privacy_hub.web`: provides a small local web UI using only Python standard library modules.

## Data Flow

1. User enters paper metadata through the CLI or local web form.
2. Input is bounded and normalized before a `Paper` object is created.
3. The repository writes JSON through a temporary file and atomic replacement when the platform allows it. If the host blocks replacement, it safely falls back to a normal local write.
4. Search reads local JSON and filters records in memory.
5. Export writes JSON or CSV only when the user asks for it.

## Storage

The default database path is `data/papers.json`. This file is ignored by Git to reduce accidental disclosure. Teams can back up or encrypt the data directory with their own approved tooling.
