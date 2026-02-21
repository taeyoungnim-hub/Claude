# CLAUDE.md

This file provides guidance for AI assistants (Claude Code and similar tools) working in this repository.

---

## Repository Overview

**Repository:** taeyoungnim-hub/Claude
**Description:** Personalized AI Research Agent for Market Analysis & Business Intelligence

A Python-based multi-model research agent that combines OpenAI GPT and Anthropic Claude to perform web research, local file analysis, and API data fetching — producing structured markdown reports.

---

## Git Workflow

### Branching Strategy

- **Main branch:** `main` (protected; never push directly)
- **Feature branches:** `claude/<short-description>-<session-id>` for AI-assisted work
- **Human feature branches:** `feature/<description>` or `fix/<description>`

### Commit Conventions

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <short summary>

[optional body]
```

**Types:**
- `feat` — a new feature
- `fix` — a bug fix
- `docs` — documentation only changes
- `refactor` — code change that neither fixes a bug nor adds a feature
- `test` — adding or updating tests
- `chore` — build process, tooling, or dependency updates
- `ci` — CI/CD configuration changes

**Examples:**
```
feat(auth): add JWT token refresh logic
fix(api): handle null response from user endpoint
docs: update CLAUDE.md with project structure
```

### Push Protocol

```bash
# Always push with tracking flag
git push -u origin <branch-name>
```

If a push fails due to network errors, retry up to 4 times with exponential backoff (2s, 4s, 8s, 16s).

---

## Development Principles

### Code Quality

- Prefer simple, readable code over clever code
- Avoid over-engineering — only add what is needed for the current task
- Do not add docstrings, comments, or type annotations to code you did not change
- Remove dead code entirely rather than commenting it out
- Validate only at system boundaries (user input, external APIs), not internally

### Security

Never introduce:
- Command injection vulnerabilities
- SQL injection (use parameterized queries)
- XSS vulnerabilities (escape user-controlled output)
- Hardcoded secrets or credentials — use environment variables
- Sensitive data logged to stdout/stderr

### Testing

- Write tests alongside new features
- Tests should be deterministic and isolated (no shared state between tests)
- Prefer unit tests; use integration tests only where behavior spans multiple systems
- Do not mock things that don't need to be mocked

### File Management

- NEVER create files unless absolutely necessary
- ALWAYS prefer editing an existing file to creating a new one
- Never generate or commit binary files, build artifacts, or dependency directories

---

## Environment Variables

Secrets and configuration should be stored in environment variables, never committed to the repository. A `.env.example` file (committed, no real values) should document required variables when the project grows.

---

## AI Assistant Guidelines

When working in this repository, Claude Code and other AI assistants should:

1. **Read before editing** — always read the relevant file(s) before making changes
2. **Use the TodoWrite tool** to plan and track multi-step tasks
3. **Stay focused** — only make changes directly requested or clearly necessary
4. **Respect branch rules** — develop on the designated `claude/...` branch; never push to `main`
5. **Commit often** — make small, descriptive commits; avoid giant monolithic commits
6. **Never skip hooks** — do not use `--no-verify` unless explicitly instructed
7. **Prefer parallel tool calls** — when multiple independent operations are needed, run them concurrently
8. **Verify before claiming done** — run tests or linters to confirm correctness before marking a task complete

### What AI Assistants Should NOT Do

- Introduce backwards-compatibility shims or rename unused variables with `_` prefix
- Add helper utilities or abstractions for one-time operations
- Design for hypothetical future requirements
- Add error handling for scenarios that cannot happen
- Use feature flags when a direct code change is simpler

---

## Project Structure

```
/
├── CLAUDE.md              # This file
├── .env.example           # Environment variable template
├── .gitignore             # Git ignore rules
├── requirements.txt       # Python dependencies
├── main.py                # CLI entry point
├── agent/
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── core.py            # Agent orchestrator
│   ├── models.py          # Multi-model router (GPT + Claude)
│   ├── report.py          # Markdown report generator
│   └── tools/
│       ├── __init__.py
│       ├── web_search.py  # Web search & scraping
│       ├── file_analyzer.py  # CSV/Excel/JSON analysis
│       └── data_fetcher.py   # REST API data fetching
├── tests/
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_models.py
│   ├── test_tools.py
│   └── test_report.py
└── reports/               # Generated report output (gitignored)
```

## Running the Agent

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Interactive mode
python main.py

# Single query mode
python main.py "한국 전기차 시장 경쟁사 분석"

# With local file analysis
python main.py "매출 트렌드 분석" --file data.csv

# With specific URL
python main.py "시장 동향 요약" --url https://example.com/report
```

## Running Tests

```bash
pytest tests/ -v
```

---

## Updating This File

This file should be kept current. When significant changes are made to the project — new dependencies, changed directory structures, new tooling, altered conventions — update this document as part of the same PR.
