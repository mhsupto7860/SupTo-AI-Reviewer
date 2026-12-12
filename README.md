# SupTo AI Reviewer

AI-powered GitHub Pull Request review assistant. It summarizes pull requests and flags potential bugs, security concerns, and maintainability issues.

> **Status:** Early MVP. AI review requires an OpenAI-compatible API endpoint and API key configured as GitHub Actions secrets.

## Features
- Runs when a pull request is opened, reopened, or synchronized.
- Reads changed-file patches; does not check out or execute PR code.
- Produces a concise summary and prioritized findings.
- Posts one review report as a PR conversation comment.
- Supports OpenAI-compatible chat-completions providers.

## Setup
1. Open **Settings → Secrets and variables → Actions**.
2. Add secret `AI_API_KEY`.
3. Add variables `AI_BASE_URL` (for example, `https://api.openai.com/v1`) and `AI_MODEL` (a model supported by your provider).
4. Ensure GitHub Actions is enabled.

The workflow uses the built-in `GITHUB_TOKEN`. Fork-originated PRs are skipped by default because repository secrets are not available safely to them.

## Permissions
The workflow requests `contents: read` and `pull-requests: write`. It never approves, merges, or modifies code.

## Local syntax check
```bash
pip install -r requirements.txt
python -m compileall -q src
```

AI findings are suggestions, not proof. Always verify them. Large diffs are truncated to control context size and cost.

## License
MIT
