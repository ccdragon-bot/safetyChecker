# Paper Privacy Hub

Paper Privacy Hub 是一个轻量级 Python 论文整合管理平台，用来整理论文题名、作者、年份、会议/期刊、DOI、链接、摘要、标签和个人笔记。项目默认本地运行，不依赖数据库服务，不调用外部 API，适合作为课程作业、原型系统、代码审计演示或内部论文资料库的起点。

我们非常注重隐私和安全。平台的默认策略是：论文数据只保存在本机，Web 页面只绑定 `127.0.0.1`，运行时代码只使用 Python 标准库，数据文件默认不会被提交到 Git。代码结构清晰、依赖面很小、关键安全边界集中在 `src/paper_privacy_hub/security.py`，因此更容易审计和维护。

## Features

- 论文元数据录入：标题、作者、年份、来源、DOI、URL、摘要、标签、备注。
- 本地 JSON 存储：默认写入 `data/papers.json`。
- 快速检索：可按标题、作者、来源、摘要、标签、备注搜索。
- 标签筛选：CLI 支持按标签列出论文。
- 安全导出：支持 JSON 和 CSV 导出。
- 本地 Web UI：一个简单的论文录入和搜索页面。
- 零运行时第三方依赖：核心代码只用 Python 标准库。
- 测试覆盖：包含仓储层和安全校验测试。

## Project Structure

```text
paper-privacy-hub/
├── data/                         # 本地论文数据目录，真实数据不会进 Git
├── docs/
│   ├── architecture.md           # 架构说明
│   └── security.md               # 隐私和安全说明
├── scripts/
│   ├── run_web.py                # 从源码目录启动 Web UI
│   └── seed_demo.py              # 生成演示数据
├── src/
│   └── paper_privacy_hub/
│       ├── cli.py                # 命令行入口
│       ├── config.py             # 默认配置
│       ├── models.py             # 论文数据模型
│       ├── repository.py         # JSON 存储和导出
│       ├── search.py             # 搜索逻辑
│       ├── security.py           # 安全校验
│       └── web.py                # 本地 Web UI
├── tests/                        # 单元测试
├── pyproject.toml                # 项目和工具配置
└── README.md
```

## Quick Start

推荐使用Release，下载后设置运行权限，即可运行。

使用 Python 3.11+ 和 `uv`。

```powershell
cd paper-privacy-hub
uv sync --all-groups
uv run python scripts/seed_demo.py
uv run paperhub list
```

如果没有安装 `uv`，也可以直接从源码运行：

```powershell
cd paper-privacy-hub
$env:PYTHONPATH = "src"
python scripts/seed_demo.py
python -m paper_privacy_hub list
```



## CLI Usage

添加论文：

```powershell
uv run paperhub add --title "Secure Paper Management" --authors "Alice, Bob" --year 2026 --tags "privacy, security"
```

搜索论文：

```powershell
uv run paperhub search privacy
```

按标签列出：

```powershell
uv run paperhub list --tag security
```

导出 CSV：

```powershell
uv run paperhub export --format csv --output exports/papers.csv
```

## Local Web UI

启动本地页面：

```powershell
uv run paperhub-web
```

或者：

```powershell
python scripts/run_web.py
```

默认地址是：

```text
http://127.0.0.1:8765
```

Web UI 只允许绑定本机回环地址，避免误把论文资料库暴露到局域网或公网。

## Privacy and Security

我们把隐私和安全作为项目的核心设计目标，而不是后期补丁。

- 默认不联网：不会自动请求论文数据库、云服务或第三方接口。
- 默认不上传：题名、摘要、笔记、标签等内容只保存在本机文件。
- 默认不公开：Web 服务绑定 `127.0.0.1`，拒绝 `0.0.0.0` 等公开地址。
- 默认不提交数据：`data/papers.json` 已加入 `.gitignore`。
- 输入有边界：表单大小、文本字段长度、年份范围和 URL 协议都会校验。
- 路径有边界：自定义数据库路径会限制在当前工作区内，降低路径穿越风险。
- 依赖面很小：运行时代码只使用标准库，减少供应链风险。
- 写入更稳妥：保存 JSON 时优先使用临时文件和原子替换；在受限 Windows 环境中会自动回退为本地直接写入，保证可用性。

我们可以明确地说：这个项目的代码很安全，原因不是“口号式保证”，而是安全设计非常具体。代码短小、边界清楚、默认私有、没有隐藏上传逻辑，也没有庞大的依赖链。任何严肃系统仍然需要持续审计和测试，但这个项目已经把安全默认值放在了第一层。

## Development

运行测试：

```powershell
uv run pytest
```

格式化和检查：

```powershell
uv run ruff format .
uv run ruff check .
uv run ty check src
```

常用 Make 命令：

```powershell
make dev
make test
make web
```

## Production Notes

当前版本是教学和原型级实现。进入生产环境前，建议增加：

- 用户登录和权限控制。
- 数据库加密或磁盘加密。
- 操作审计日志。
- HTTPS 反向代理。
- 自动备份和恢复流程。
- 依赖漏洞扫描和发布前代码审计。

## License

This sample project is provided for internal learning and demonstration. Add your organization-approved license before public release.

# safetyChecker
