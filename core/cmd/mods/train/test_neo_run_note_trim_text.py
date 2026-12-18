import unittest

from neo_run_note_trim_text import neo_run_note_trim_text


class NeoRunNoteTrimTextTest(unittest.TestCase):
    # 正常系: 前後の空白を除くことを確認する

    def test_strips_surrounding_spaces(self):
        self.assertEqual(neo_run_note_trim_text("  覚え書き \n"), "覚え書き")

    # 範囲境界: 100 字ちょうどは切らず、101 字からは「…」で切ることを確認する

    def test_boundary_100_is_kept_and_101_is_cut(self):
        self.assertEqual(neo_run_note_trim_text("a" * 100), "a" * 100)
        self.assertEqual(neo_run_note_trim_text("a" * 101), "a" * 100 + "…")

    # 型エラー: str 以外を拒否することを確認する

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_run_note_trim_text(["覚え書き"])
