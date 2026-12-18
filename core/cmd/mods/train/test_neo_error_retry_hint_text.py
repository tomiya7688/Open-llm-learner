import unittest

from neo_error_retry_hint_text import neo_error_retry_hint_text


class NeoErrorRetryHintTextTest(unittest.TestCase):
    # 正常系: 再試行可否ごとのヒント文を確認する

    def test_retryable_returns_retry_hint(self):
        self.assertEqual(neo_error_retry_hint_text(True), "もう一度試してください")

    def test_not_retryable_returns_settings_hint(self):
        self.assertEqual(neo_error_retry_hint_text(False), "設定を見直してください")

    # 拒否系: bool 以外の型を確認する

    def test_rejects_non_bool(self):
        with self.assertRaises(TypeError):
            neo_error_retry_hint_text(1)
        with self.assertRaises(TypeError):
            neo_error_retry_hint_text("True")
        with self.assertRaises(TypeError):
            neo_error_retry_hint_text(None)


if __name__ == "__main__":
    unittest.main()
