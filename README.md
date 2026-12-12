# SupTo AI Reviewer

AI-powered GitHub Pull Request review assistant. It summarizes pull requests and flags potential bugs, security concerns, and maintainability issues.

> **Status:** Early MVP. Test with non-sensitive code before enabling on important repositories.

## Features
- Runs when a pull request is opened, reopened, marked ready, or updated with new commits.
- Reads changed-file patches only; it never checks out or executes PR-head code.
- Produces a concise summary and prioritized findings.
- Updates its existing PR comment instead of posting a new comment on every push.
- Uses an OpenAI-compatible chat-completions API. Gemini is the default provider.

## Reuse in another repository

The reusable workflow is published at `mhsupto7860/SupTo-AI-Reviewer/.github/workflows/reusable-review.yml@main`.

1. Add a repository Actions secret named `AI_API_KEY` in the repository you want reviewed.
2. Add this file as `.github/workflows/ai-review.yml` in that repository:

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

3. Enable GitHub Actions. Optional repository secrets `AI_BASE_URL` and `AI_MODEL` can override the defaults. The caller workflow deliberately skips fork-originated PRs; do not pass API secrets to untrusted code.

The reusable workflow checks out only this project's trusted `main` branch, runs its unit tests, then reviews the caller repository's PR through GitHub's API. It never checks out or executes the PR head.

## Configure Gemini
1. Create an API key in [Google AI Studio](https://aistudio.google.com/app/apikey).
2. In this repository open **Settings → Secrets and variables → Actions → Secrets**.
3. Add a repository secret named \`AI_API_KEY\` and paste the key.
4. Under **Variables**, optionally add:
   - \`AI_BASE_URL\`: \`https://generativelanguage.googleapis.com/v1beta/openai\`
   - \`AI_MODEL\`: \`gemini-3.5-flash\`
5. Ensure GitHub Actions is enabled.

If the two variables are omitted, the script defaults to the Gemini endpoint and model shown above. Check Google AI Studio for current model access and quota limits.

**Privacy note:** Gemini API free-tier data handling may differ from paid-tier handling. Review Google's current terms before sending confidential or sensitive source code.

## Fork pull requests and workflow security
Fork-originated PRs are skipped by default. The workflow uses the unprivileged \`pull_request\` event, checks out only the trusted default branch for its review script, and never checks out or executes PR-head code. It requests only the permissions listed below.

## Permissions
The workflow requests only \`contents: read\` and \`pull-requests: write\`. It does not approve, merge, or modify source code.

## Local syntax check
\`\`\`bash
pip install -r requirements.txt
python -m compileall -q src
\`\`\`

AI findings are suggestions, not proof. The bot is not a security certification and does not replace human review. Large diffs and files without text patches may be omitted.

## License
MIT
