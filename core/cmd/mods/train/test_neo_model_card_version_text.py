import unittest

from neo_model_card_version_text import neo_model_card_version_text


class ModelCardVersionTextTest(unittest.TestCase):
    # 正常系: 「版 N（作成 日付）」の形になることを確かめる

    def test_formats_version_and_date(self):
        self.assertEqual(
            neo_model_card_version_text(3, "2026-12-18"),
            "版 3（作成 2026-12-18）",
        )

    # 範囲境界: 版 1 と閏日を確かめる

    def test_minimum_version_and_leap_day_are_accepted(self):
        self.assertEqual(
            neo_model_card_version_text(1, "2024-02-29"),
            "版 1（作成 2024-02-29）",
        )

    def test_version_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_model_card_version_text(0, "2026-12-18")

    def test_bad_format_or_unreal_date_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_model_card_version_text(1, "2026/12/18")
        with self.assertRaises(ValueError):
            neo_model_card_version_text(1, "2026-2-18")
        with self.assertRaises(ValueError):
            neo_model_card_version_text(1, "2026-02-30")

    # 拒否系: 型違い（bool を含む）を確かめる

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_model_card_version_text(True, "2026-12-18")
        with self.assertRaises(TypeError):
            neo_model_card_version_text(1.0, "2026-12-18")
        with self.assertRaises(TypeError):
            neo_model_card_version_text(1, None)


if __name__ == "__main__":
    unittest.main()
