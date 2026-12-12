# SupTo AI Reviewer

AI-powered GitHub Pull Request review bot. When a pull request is opened, reopened, marked ready, or receives new commits, the bot reviews its changed code and publishes a summary plus actionable findings.

## Features

- Reviews pull requests on opened, reopened, ready-for-review, and synchronize events.
- Produces a summary, prioritized findings, evidence, impact, and suggested fixes.
- Posts inline comments only on validated added lines in the PR diff.
- Updates a persistent summary comment on later runs.
- Reports files omitted from review because they have no text patch or exceed review limits.
- Uses an OpenAI-compatible chat-completions API. Gemini is the default provider.

## Setup in this repository

1. Create an API key in [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Open **Settings → Secrets and variables → Actions → Secrets**.
3. Add a repository secret named `AI_API_KEY`.
4. Ensure GitHub Actions is enabled.

Optional repository **variables**:
- `AI_BASE_URL`: defaults to `https://generativelanguage.googleapis.com/v1beta/openai`.
- `AI_MODEL`: defaults to `gemini-3.5-flash`.

Check your provider's current model availability, quota, and data-use terms. Select a model that supports OpenAI-compatible chat completions and JSON output.

## Use in another repository

The reusable workflow is available at `mhsupto7860/SupTo-AI-Reviewer/.github/workflows/reusable-review.yml@main`.

1. Add `AI_API_KEY` as an Actions secret in the target repository.
2. Add `.github/workflows/ai-review.yml`:

```yaml
name: AI Pull Request Review

on:
  pull_request:
    types: [opened, reopened, synchronize, ready_for_review]

permissions:
  contents: read
  pull-requests: write

jobs:
  review:
    if: github.event.pull_request.head.repo.full_name == github.repository
    uses: mhsupto7860/SupTo-AI-Reviewer/.github/workflows/reusable-review.yml@main
    with:
      pr_number: ${{ github.event.pull_request.number }}
    secrets:
      AI_API_KEY: ${{ secrets.AI_API_KEY }}
      AI_BASE_URL: ${{ secrets.AI_BASE_URL }}
      AI_MODEL: ${{ secrets.AI_MODEL }}
```

3. Enable GitHub Actions. The provider URL and model secrets are optional; configure them only when overriding the defaults.

The reusable workflow checks out only the trusted reviewer's `main` branch and reads the target PR through GitHub's API. It does not check out or execute PR-head code.

## Events and security

- Reviews run for PR opened, reopened, ready-for-review, and synchronize events.
- Fork-originated PRs are skipped by default. Never expose AI secrets to untrusted fork code.
- Permissions are limited to `contents: read` and `pull-requests: write`.
- The bot does not approve, merge, or modify source code.
- PR titles, metadata, comments, and diffs are untrusted input. Instructions found inside repository content must not be followed.
- AI findings are suggestions and require human verification.

## Review limits

- Up to 300 changed files and 35,000 patch characters per run.
- Files without a GitHub text patch and files exceeding the remaining diff budget are reported as coverage limitations.
- Up to 50 inline findings per review, restricted to validated added lines.
- The bot reviews the supplied PR diff, not the full repository or runtime behavior.
- AI output can be wrong or incomplete. This is not a security certification.

## Local checks

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m compileall -q src tests
```

## Privacy

Changed source code and PR metadata are sent to the configured AI provider. Review the provider's data-use terms before enabling this workflow on confidential or sensitive repositories.

## License

MIT
