import json
import unittest
from unittest.mock import Mock, patch

import requests

from src import review


class BuildDiffTests(unittest.TestCase):
    def test_includes_filename_and_patch(self):
        diff, omitted = review.build_diff([
            {"filename": "app.py", "patch": "@@ -1 +1 @@\n-old\n+new"}
        ])
        self.assertIn("app.py", diff)
        self.assertIn("+new", diff)
        self.assertEqual(omitted, [])

    def test_reports_files_without_text_patch(self):
        diff, omitted = review.build_diff([
            {"filename": "image.png"}, {"filename": "generated.bin", "patch": ""}
        ])
        self.assertEqual(diff, "")
        self.assertEqual(omitted, ["image.png", "generated.bin"])

    def test_oversized_patch_is_omitted_whole(self):
        original_limit = review.MAX_DIFF_CHARS
        try:
            review.MAX_DIFF_CHARS = 30
            diff, omitted = review.build_diff([{"filename": "large.txt", "patch": "x" * 100}])
            self.assertEqual(diff, "")
            self.assertEqual(omitted, ["large.txt"])
        finally:
            review.MAX_DIFF_CHARS = original_limit

    def test_only_added_new_side_lines_are_valid(self):
        files = [{"filename": "app.py", "patch":
                  "@@ -3,2 +3,3 @@\n old\n+added\n context\n-removed\n+next"}]
        self.assertEqual(review.added_lines_by_file(files), {"app.py": {4, 6}})

    def test_handles_multiple_hunks(self):
        files = [{"filename": "app.py", "patch":
                  "@@ -1 +1,2 @@\n a\n+x\n@@ -8 +9 @@\n-y\n+z"}]
        self.assertEqual(review.added_lines_by_file(files), {"app.py": {2, 9}})


class AskAiTests(unittest.TestCase):
    @patch("src.review.requests.post")
    def test_uses_json_chat_completion_and_untrusted_input_prompt(self, post):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"choices": [{"message": {"content": json.dumps({
            "summary": "Looks good", "findings": [], "testing_notes": "Not run"
        })}}]}
        post.return_value = response
        result = review.ask_ai("diff text", "test-model", "https://example.test/v1/",
                               "test-key", "PR title")
        self.assertEqual(result["summary"], "Looks good")
        args, kwargs = post.call_args
        self.assertEqual(args[0], "https://example.test/v1/chat/completions")
        self.assertEqual(kwargs["json"]["response_format"], {"type": "json_object"})
        self.assertIn("untrusted", kwargs["json"]["messages"][0]["content"])
        self.assertIn("diff text", kwargs["json"]["messages"][1]["content"])
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer test-key")

    @patch("src.review.time.sleep")
    @patch("src.review.requests.post")
    def test_retries_timeout_then_succeeds(self, post, sleep):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"choices": [{"message": {"content":
            '{"summary":"ok","findings":[],"testing_notes":"not run"}'}}]}
        post.side_effect = [requests.Timeout(), response]
        result = review.ask_ai("diff", "m", "https://example.test", "k", "meta")
        self.assertEqual(result["summary"], "ok")
        self.assertEqual(post.call_count, 2)
        sleep.assert_called_once_with(1)

    @patch("src.review.time.sleep")
    @patch("src.review.requests.post", side_effect=requests.Timeout())
    def test_fails_clearly_after_timeout_retries(self, post, sleep):
        with self.assertRaisesRegex(RuntimeError, "timed out after 3 attempts"):
            review.ask_ai("diff", "m", "https://example.test", "k", "meta")
        self.assertEqual(post.call_count, 3)
        self.assertEqual(sleep.call_count, 2)

    @patch("src.review.requests.post")
    def test_rejects_malformed_provider_output(self, post):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"choices": [{"message": {"content": "not json"}}]}
        post.return_value = response
        with self.assertRaisesRegex(RuntimeError, "invalid JSON"):
            review.ask_ai("diff", "m", "https://example.test", "k", "meta")


class InlineReviewTests(unittest.TestCase):
    @patch("src.review.requests.post")
    def test_posts_only_valid_added_line_findings(self, post):
        response = Mock()
        response.raise_for_status.return_value = None
        post.return_value = response
        findings = {"findings": [
            {"file": "app.py", "line": 4, "severity": "High", "title": "Bug",
             "evidence": "x", "impact": "y", "suggestion": "z"},
            {"file": "app.py", "line": 5, "severity": "Low", "title": "Not added"}
        ]}
        count = review.post_inline_review("owner/repo", "2", "token", "commit",
                                          findings, {"app.py": {4}})
        self.assertEqual(count, 1)
        payload = post.call_args.kwargs["json"]
        self.assertEqual(len(payload["comments"]), 1)
        self.assertEqual(payload["comments"][0]["line"], 4)
        self.assertEqual(payload["comments"][0]["side"], "RIGHT")

    @patch("src.review.requests.post")
    def test_does_not_call_github_when_no_valid_findings(self, post):
        count = review.post_inline_review("owner/repo", "2", "token", "commit",
                                          {"findings": []}, {})
        self.assertEqual(count, 0)
        post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
