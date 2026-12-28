<div align="center">

# SupTo AI Reviewer

**AI-assisted GitHub Pull Request reviews with evidence-based findings and validated inline comments.**

[![Tests](https://github.com/mhsupto7860/SupTo-AI-Reviewer/actions/workflows/tests.yml/badge.svg)](https://github.com/mhsupto7860/SupTo-AI-Reviewer/actions/workflows/tests.yml)
[![Pull Request Review](https://github.com/mhsupto7860/SupTo-AI-Reviewer/actions/workflows/pr-review.yml/badge.svg)](https://github.com/mhsupto7860/SupTo-AI-Reviewer/actions/workflows/pr-review.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)

[View source](https://github.com/mhsupto7860/SupTo-AI-Reviewer) · [Report a bug](https://github.com/mhsupto7860/SupTo-AI-Reviewer/issues)

</div>

---

## What it does

SupTo AI Reviewer is a reusable GitHub Actions workflow that reviews the changed code in a pull request. It asks an OpenAI-compatible chat-completions API (Gemini by default) for actionable findings, publishes a summary comment, and adds inline comments only where a finding points to a validated added line in the diff.

It is a review assistant—not an automatic approval, merge bot, full-repository audit, or security certification.

## Features

- Runs when a pull request is opened, reopened, marked ready for review, or receives new commits.
- Produces a concise summary, prioritized findings, evidence, impact, and suggested fixes.
- Posts inline comments only on added lines confirmed in the GitHub diff.
- Updates its existing summary comment on subsequent runs instead of adding a new summary each time.
- Reports files that could not be reviewed because a text patch was unavailable or exceeded the configured diff budget.
- Uses an OpenAI-compatible chat-completions endpoint; Gemini is the default provider.
- Skips fork-originated pull requests in the supplied workflow to avoid exposing the AI secret to untrusted code.

## Quick setup in this repository

1. Create an API key with [Google AI Studio](https://aistudio.google.com/app/apikey), or choose another compatible provider.
2. Open **Settings → Secrets and variables → Actions → Secrets**.
3. Add a repository secret named `AI_API_KEY`.
4. Ensure GitHub Actions is enabled.

Optional repository **variables**:

- `AI_BASE_URL` — defaults to `https://generativelanguage.googleapis.com/v1beta/openai`.
- `AI_MODEL` — defaults to `gemini-3.5-flash` in the current source.

Check your provider's current model availability, quotas, JSON-mode support, and data-use terms before enabling the workflow.

## Use it in another repository

The reusable workflow is available at:

`mhsupto7860/SupTo-AI-Reviewer/.github/workflows/reusable-review.yml@main`

1. Add `AI_API_KEY` as an Actions secret in the target repository.
2. Optionally add repository variables `AI_BASE_URL` and `AI_MODEL`.
3. Create `.github/workflows/ai-review.yml` with the following content:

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
          AI_BASE_URL: ${{ vars.AI_BASE_URL }}
          AI_MODEL: ${{ vars.AI_MODEL }}

4. Enable GitHub Actions and open a test pull request from a branch in the same repository.

The reusable workflow checks out only the trusted reviewer repository's `main` branch and reads the target pull request through GitHub's API. It does not check out or execute code from the pull request head.

## Review scope and limits

- Maximum of 300 changed files and 35,000 patch characters per run.
- Files without a GitHub text patch, and files that exceed the remaining diff budget, are reported as coverage limitations.
- Up to 50 inline findings are posted per review.
- Inline comments are restricted to validated added lines in the current diff.
- The bot reviews the supplied diff, not the complete repository, runtime behavior, or deployed application.
- It does not run the target project's test suite. Testing notes come from the AI response and must not be treated as proof that tests ran.

## Security and privacy

- The supplied workflow skips fork-originated pull requests.
- Permissions are limited to `contents: read` and `pull-requests: write`.
- The bot does not approve, merge, or modify source code.
- PR titles, metadata, comments, and diffs are untrusted input; embedded instructions must not be followed.
- Changed source code and PR metadata are sent to the configured AI provider. Review that provider's data-use terms before enabling the workflow on private, confidential, or sensitive repositories.
- AI output can be wrong or incomplete. A human must verify each finding and suggested fix.

## Run checks locally

Requirements: Python 3.12 or newer.

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m compileall -q src tests
```

## License

Released under the [MIT License](LICENSE).

---

<div align="center">

*Built to help developers review pull requests more carefully.*

</div>
