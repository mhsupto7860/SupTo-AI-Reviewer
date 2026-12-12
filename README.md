# SupTo AI Reviewer

AI-powered GitHub Pull Request review assistant. It summarizes pull requests and flags potential bugs, security concerns, and maintainability issues.

> **Status:** Early MVP. Test with non-sensitive code before enabling on important repositories.

## Features
- Runs when a pull request is opened, reopened, marked ready, or updated with new commits.
- Reads changed-file patches only; it never checks out or executes PR-head code.
- Produces a concise summary and prioritized findings.
- Updates its existing PR comment instead of posting a new comment on every push.
- Uses an OpenAI-compatible chat-completions API. Gemini is the default provider.

## Configure Gemini (free tier available)
1. Create an API key in [Google AI Studio](https://aistudio.google.com/app/apikey).
2. In this repository open **Settings → Secrets and variables → Actions → Secrets**.
3. Add a repository secret named `AI_API_KEY` and paste the key.
4. Under **Variables**, optionally add:
   - `AI_BASE_URL`: `https://generativelanguage.googleapis.com/v1beta/openai`
   - `AI_MODEL`: `gemini-2.5-flash`
5. Ensure GitHub Actions is enabled.

If the two variables are omitted, the script defaults to the Gemini endpoint and model shown above. Model availability and free quotas can change; check your AI Studio usage page.

**Privacy note:** Gemini's free tier may use submitted content to improve Google's products. Do not send confidential, private, or sensitive source code unless you have reviewed the provider's current data terms and have permission to do so.

## Fork pull requests and workflow security
Fork-originated PRs are skipped by default. The workflow uses `pull_request_target` so repository secrets can be accessed for same-repository PRs. This event is privileged: the workflow therefore checks out only the trusted default branch, never checks out or executes PR-head code, and treats all PR metadata and diff text as untrusted input. Do not change this checkout behavior. It requests only the permissions listed below.

## Permissions
The workflow requests only `contents: read` and `pull-requests: write`. It does not approve, merge, or modify source code.

## Local syntax check
```bash
pip install -r requirements.txt
python -m compileall -q src
```

AI findings are suggestions, not proof. The bot is not a security certification and does not replace human review. Large diffs and files without text patches may be omitted.

## License
MIT
