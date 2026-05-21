# Privacy and Security Notes

Paper Privacy Hub is built around a simple promise:论文数据先属于使用者本人。默认配置不会把题名、作者、摘要、笔记、标签或 DOI 上传到任何第三方服务。

## Security Defaults

- Local-first storage: records are saved in `data/papers.json`.
- No default network calls: the application does not call external APIs.
- Loopback-only web UI: the server refuses non-local bind addresses such as `0.0.0.0`.
- Minimal dependency surface: runtime code uses only the Python standard library.
- Input limits: text fields and web form bodies are bounded.
- URL allowlist: only `http://` and `https://` links are accepted.
- Path confinement: custom database paths must stay inside the current workspace.
- Safer writes: JSON data is written through a temporary file and then replaced when the platform permits it, with a local direct-write fallback for restricted Windows environments.
- Private-by-default Git behavior: local paper data is excluded in `.gitignore`.

## Threat Model

This demo protects against common accidental exposure risks: committing local paper notes, binding a web UI to the public network, storing data through hidden cloud services, and accepting unbounded form payloads.

It is not a replacement for enterprise authentication, disk encryption, centralized audit logging, or a full security review. For production use, add authentication, transport security, encrypted storage, role-based access control, and regular dependency scanning.

## Why We Say the Code Is Safe

The code is small, readable, and easy to audit. Security checks are explicit instead of hidden in framework magic, and the project avoids unnecessary dependencies. That does not mean any software can be called absolutely secure; it means this project keeps a narrow attack surface and makes safe behavior the default.
