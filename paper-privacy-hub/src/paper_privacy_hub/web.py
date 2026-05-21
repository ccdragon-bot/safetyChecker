"""A tiny local-only web interface for Paper Privacy Hub."""

from __future__ import annotations

import argparse
import html
import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

from paper_privacy_hub.config import DEFAULT_WEB_HOST, DEFAULT_WEB_PORT
from paper_privacy_hub.models import Paper
from paper_privacy_hub.repository import repository_from_workspace
from paper_privacy_hub.security import MAX_FORM_BYTES, SecurityError, ensure_local_bind


def page(title: str, body: str) -> bytes:
    """Render a small HTML page."""
    document = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: Inter, "Segoe UI", Arial, sans-serif;
      background: #f6f7fb;
      color: #1d2733;
    }}
    body {{ margin: 0; }}
    header {{
      background: #12324a;
      color: white;
      padding: 22px min(5vw, 56px);
    }}
    main {{
      display: grid;
      gap: 18px;
      grid-template-columns: minmax(280px, 360px) 1fr;
      padding: 24px min(5vw, 56px);
    }}
    section, form {{
      background: white;
      border: 1px solid #dfe5ec;
      border-radius: 8px;
      padding: 16px;
    }}
    label {{ display: block; font-size: 13px; font-weight: 700; margin-top: 10px; }}
    input, textarea {{
      box-sizing: border-box;
      width: 100%;
      margin-top: 5px;
      padding: 9px 10px;
      border: 1px solid #bac7d4;
      border-radius: 6px;
      font: inherit;
    }}
    button, .button {{
      display: inline-block;
      margin-top: 12px;
      padding: 9px 12px;
      border: 0;
      border-radius: 6px;
      background: #0b6e69;
      color: white;
      font-weight: 700;
      text-decoration: none;
      cursor: pointer;
    }}
    .toolbar {{ display: flex; gap: 10px; align-items: end; margin-bottom: 14px; }}
    .toolbar form {{ display: flex; flex: 1; gap: 10px; padding: 0; border: 0; }}
    .paper {{
      border: 1px solid #dfe5ec;
      border-radius: 8px;
      padding: 12px;
      margin-top: 10px;
    }}
    .meta {{ color: #5a6878; font-size: 13px; }}
    .tags {{ color: #0b6e69; font-size: 13px; font-weight: 700; }}
    @media (max-width: 860px) {{
      main {{ grid-template-columns: 1fr; }}
      .toolbar, .toolbar form {{ display: block; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>Paper Privacy Hub</h1>
    <p>本地优先的论文整合管理平台，默认不上传、不联网、不共享。</p>
  </header>
  <main>{body}</main>
</body>
</html>"""
    return document.encode("utf-8")


def render_form() -> str:
    """Render the add-paper form."""
    return """
<form method="post" action="/papers">
  <h2>录入论文</h2>
  <label>标题<input name="title" required maxlength="300"></label>
  <label>作者<input name="authors" placeholder="Alice, Bob"></label>
  <label>年份<input name="year" inputmode="numeric"></label>
  <label>会议/期刊<input name="venue"></label>
  <label>DOI<input name="doi"></label>
  <label>链接<input name="url" placeholder="https://example.org/paper"></label>
  <label>标签<input name="tags" placeholder="privacy, survey"></label>
  <label>摘要<textarea name="abstract" rows="5"></textarea></label>
  <label>备注<textarea name="notes" rows="3"></textarea></label>
  <button type="submit">保存论文</button>
</form>
"""


def render_papers(repo_query: str, papers: list[Paper]) -> str:
    """Render the paper list."""
    query_value = html.escape(repo_query)
    rows = []
    for paper in papers:
        title = html.escape(paper.title)
        authors = html.escape(", ".join(paper.authors))
        venue = html.escape(paper.venue)
        tags = html.escape(", ".join(paper.tags))
        abstract = html.escape(paper.abstract)
        rows.append(
            f"""
<article class="paper">
  <h3>{title}</h3>
  <p class="meta">{paper.year or ""} · {authors} · {venue}</p>
  <p class="tags">{tags}</p>
  <p>{abstract}</p>
</article>
"""
        )
    content = "\n".join(rows) if rows else "<p>暂无论文，先录入一篇。</p>"
    return f"""
<section>
  <div class="toolbar">
    <form method="get" action="/">
      <input name="q" value="{query_value}" placeholder="搜索标题、作者、标签、摘要">
      <button type="submit">搜索</button>
    </form>
    <a class="button" href="/export.json">导出 JSON</a>
  </div>
  <h2>论文库</h2>
  {content}
</section>
"""


def make_handler(repo_path: str | None) -> type[BaseHTTPRequestHandler]:
    """Create a request handler bound to a repository path."""

    class PaperRequestHandler(BaseHTTPRequestHandler):
        server_version = "PaperPrivacyHub/0.1"

        def repo(self):
            return repository_from_workspace(Path.cwd(), repo_path)

        def send_html(self, status: HTTPStatus, body: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/health":
                payload = b"ok\n"
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return

            if parsed.path == "/export.json":
                payload = json.dumps(
                    [paper.to_dict() for paper in self.repo().load()],
                    ensure_ascii=False,
                    indent=2,
                ).encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Disposition", "attachment; filename=papers.json")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("X-Content-Type-Options", "nosniff")
                self.end_headers()
                self.wfile.write(payload)
                return

            if parsed.path != "/":
                self.send_error(HTTPStatus.NOT_FOUND)
                return

            query = parse_qs(parsed.query).get("q", [""])[0]
            papers = self.repo().search(query) if query else self.repo().list()
            self.send_html(HTTPStatus.OK, page("Paper Privacy Hub", render_form() + render_papers(query, papers)))

        def do_POST(self) -> None:
            if urlparse(self.path).path != "/papers":
                self.send_error(HTTPStatus.NOT_FOUND)
                return

            length = int(self.headers.get("Content-Length", "0"))
            if length > MAX_FORM_BYTES:
                self.send_error(HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
                return

            payload = self.rfile.read(length).decode("utf-8")
            form = {key: values[0] for key, values in parse_qs(payload).items()}
            allowed_fields = {
                "title",
                "authors",
                "year",
                "venue",
                "doi",
                "url",
                "abstract",
                "tags",
                "notes",
            }
            paper_data = {key: value for key, value in form.items() if key in allowed_fields}
            try:
                paper = Paper.create(**paper_data)
                self.repo().add(paper)
            except (SecurityError, ValueError) as exc:
                self.send_html(HTTPStatus.BAD_REQUEST, page("Input error", f"<p>{html.escape(str(exc))}</p>"))
                return

            target = "/?" + urlencode({"q": form.get("title", "")})
            self.send_response(HTTPStatus.SEE_OTHER)
            self.send_header("Location", target)
            self.end_headers()

        def log_message(self, format: str, *args: object) -> None:
            return

    return PaperRequestHandler


def build_parser() -> argparse.ArgumentParser:
    """Build the web server CLI parser."""
    parser = argparse.ArgumentParser(description="Run the local Paper Privacy Hub web UI.")
    parser.add_argument("--host", default=DEFAULT_WEB_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_WEB_PORT)
    parser.add_argument("--db", help="Database path, limited to the current workspace.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the local-only web server."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        host = ensure_local_bind(args.host)
    except SecurityError as exc:
        parser.error(str(exc))

    server = ThreadingHTTPServer((host, args.port), make_handler(args.db))
    print(f"Paper Privacy Hub running at http://{host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server.")
    finally:
        server.server_close()
    return 0
