# SupTo AI Reviewer

AI-powered GitHub Pull Request review bot. When a pull request is opened, reopened, marked ready, or receives new commits, the bot reviews its changed code and publishes a summary plus actionable findings.

## What it does

- Automatically reviews PRs on opened, reopened, ready-for-review, and synchronize events.
- Produces a PR summary, prioritized findings, evidence, impact, and suggested fixes.
- Adds inline review comments only when the AI finding points to a line that is actually added in the PR diff.
- Updates one persistent summary comment on subsequent runs.
- Reports files that could not be reviewed because they are binary, generated, lack a text patch, or exceed review limits.
- Uses an OpenAI-compatible chat-completions API; Gemini is the default provider.

## Quick setup in this repository

1. Create an API key in [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Open repository **Settings → Secrets and variables → Actions → Secrets**.
3. Add a repository secret named \`AI_API_KEY\`.
4. Optionally add repository variables \`AI_BASE_URL\` and \`AI_MODEL\` to override defaults.
5. Ensure GitHub Actions is enabled.

Defaults:
- \`AI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai\`
- \`AI_MODEL=gemini-3.5-flash\`

Check Google AI Studio for current model availability and quota. If a model/provider does not support JSON chat-completion output, choose a compatible model/provider.

## Use it in another repository

The reusable workflow is published at \`mhsupto7860/SupTo-AI-Reviewer/.github/workflows/reusable-review.yml@main\`.

1. Add the \`AI_API_KEY\` Actions secret in the target repository.
2. Add this workflow as \`.github/workflows/ai-review.yml\`:

\`\`\`yaml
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
      pr_number: \${{ github.event.pull_request.number }}
    secrets:
      AI_API_KEY: \${{ secrets.AI_API_KEY }}
      AI_BASE_URL: \${{ secrets.AI_BASE_URL }}
      AI_MODEL: \${{ secrets.AI_MODEL }}
\`\`\`

3. Enable Actions. The optional provider settings can be configured as repository secrets in the caller repository.

The reusable workflow checks out only this trusted reviewer's main branch and reads the target PR through GitHub's API. It never checks out or executes the PR head.

## Events and security

- PR opened/reopened/ready/synchronize events trigger a review. A push to a branch with an open PR generates a PR \`synchronize\` event and is reviewed automatically.
- Fork-originated PRs are skipped by default. Do not pass AI secrets to untrusted fork code.
- The workflow requests \`contents: read\` and \`pull-requests: write\` only.
- The reviewer does not approve, merge, or modify source code.
- Repository text and diffs are treated as untrusted prompt input. Findings are suggestions and must be checked by a human.

## Limits

- Reviews at most 300 changed files and 35,000 patch characters per run.
- Files without a GitHub text patch and files too large for the remaining diff budget are listed as coverage limitations.
- Inline comments are limited to validated added lines and up to 50 findings per review.
- The bot reviews the PR diff, not the entire repository or runtime behavior.
- AI output can be wrong or incomplete; this is not a security certification.

## Local checks

\`\`\`bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m compileall -q src tests
\`\`\`

## Privacy

Source diffs are sent to the configured AI provider. Review that provider's current data-use terms before enabling the bot on confidential or sensitive repositories.

## License

MIT
