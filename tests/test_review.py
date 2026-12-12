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
            {"filename": "image.png"},
            {"filename": "generated.bin", "patch": ""}
        ])
        self.assertEqual(diff, "")
        self.assertEqual(omitted, ["image.png", "generated.bin"])

    def test_caps_diff_and_marks_truncated_file(self):
        original_limit = review.MAX_DIFF_CHARS
        try:
            review.MAX_DIFF_CHARS = 30
            diff, omitted = review.build_diff([
                {"filename": "large.txt", "patch": "x" * 100}
            ])
            self.assertLessEqual(len(diff), 30)
            self.assertEqual(diff, "")
            self.assertEqual(omitted, ["large.txt"])
        finally:
            review.MAX_DIFF_CHARS = original_limit


class AskAiTests(unittest.TestCase):
    @patch("src.review.requests.post")
    def test_uses_chat_completions_and_untrusted_input_prompt(self, post):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {
            "choices": [{"message": {"content": "### Summary\\nLooks good."}}]
        }
        post.return_value = response

        result = review.ask_ai(
            diff="diff text",
            model="test-model",
            base_url="https://example.test/v1/",
            api_key="test-key",
            metadata="PR title",
        )

        self.assertEqual(result, "### Summary\\nLooks good.")
        args, kwargs = post.call_args
        self.assertEqual(args[0], "https://example.test/v1/chat/completions")
        messages = kwargs["json"]["messages"]
        self.assertIn("untrusted data", messages[0]["content"])
        self.assertIn("diff text", messages[1]["content"])
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer test-key")


if __name__ == "__main__":
    unittest.main()
