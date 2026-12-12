import json
import unittest
from unittest.mock import Mock, patch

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


if __name__ == "__main__":
    unittest.main()
