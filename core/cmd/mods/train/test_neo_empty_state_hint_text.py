import unittest

from neo_empty_state_hint_text import neo_empty_state_hint_text


class NeoEmptyStateHintTextTest(unittest.TestCase):
    # 正常系: 0 件のときだけ案内文が出ることを確認する

    def test_returns_hint_when_empty(self):
        self.assertEqual(
            neo_empty_state_hint_text(0),
            "まだ項目がありません。最初の一件を追加してください",
        )

    def test_returns_blank_when_has_items(self):
        self.assertEqual(neo_empty_state_hint_text(1), "")
        self.assertEqual(neo_empty_state_hint_text(42), "")

    # 拒否系: 負の数と型違いを確認する

    def test_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            neo_empty_state_hint_text(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_empty_state_hint_text(False)
        with self.assertRaises(TypeError):
            neo_empty_state_hint_text(1.0)


if __name__ == "__main__":
    unittest.main()
