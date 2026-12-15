# 振付のステップ列の読み取り（choreo_steps.py）の試験（U3506）。拍の合計、順序、空白の扱い、未知の語の拒否を確かめる。
import unittest

import choreo_steps


# {"責務":"parse_steps の拍の合計・順序・拒否の条件を確かめる"}
class ParseStepsTest(unittest.TestCase):

    # {"責務":{"test_beats_summed_and_step_kept":"1 2 3 4 ターン が、拍の合計 10 とステップ名 ターン を返すことを確かめる"}}
    def test_beats_summed_and_step_kept(self):
        out = choreo_steps.parse_steps("1 2 3 4 ターン")
        self.assertEqual(out["beats"], 10)
        self.assertEqual(out["steps"], ["ターン"])

    # {"責務":{"test_order_kept":"語の出現順が items と steps に保たれることを確かめる"}}
    def test_order_kept(self):
        out = choreo_steps.parse_steps("ターン 1 ジャンプ 2 ステップ")
        self.assertEqual(out["steps"], ["ターン", "ジャンプ", "ステップ"])
        self.assertEqual(out["items"], [
            {"type": "step", "value": "ターン"},
            {"type": "beat", "value": 1},
            {"type": "step", "value": "ジャンプ"},
            {"type": "beat", "value": 2},
            {"type": "step", "value": "ステップ"},
        ])
        self.assertEqual(out["beats"], 3)

    # {"責務":{"test_whitespace_and_newlines":"連続した空白・タブ・改行の区切りでも同じ結果になることを確かめる"}}
    def test_whitespace_and_newlines(self):
        out = choreo_steps.parse_steps("  1\t2\n\n3   ホップ  ")
        self.assertEqual(out["beats"], 6)
        self.assertEqual(out["steps"], ["ホップ"])

    # {"責務":{"test_empty_text":"空の文字列と空白だけの文字列は、拍 0 でステップ無しになることを確かめる"}}
    def test_empty_text(self):
        for text in ("", "   "):
            out = choreo_steps.parse_steps(text)
            self.assertEqual(out, {"beats": 0, "steps": [], "items": []})

    # {"責務":{"test_zero_beat_and_large_number":"0 は拍として数え、大きな数も正しく合計されることを確かめる"}}
    def test_zero_beat_and_large_number(self):
        out = choreo_steps.parse_steps("0 99999999999999999999 ポーズ")
        self.assertEqual(out["beats"], 99999999999999999999)
        self.assertEqual(out["items"][0], {"type": "beat", "value": 0})

    # {"責務":{"test_unknown_word_raises":"既知でないステップ名が含まれると ValueError になることを確かめる"}}
    def test_unknown_word_raises(self):
        with self.assertRaises(ValueError):
            choreo_steps.parse_steps("1 2 ダンス")

    # {"責務":{"test_non_ascii_or_decimal_raises":"小数・負の数・全角の数字は拍ではなく未知の語として ValueError になることを確かめる"}}
    def test_non_ascii_or_decimal_raises(self):
        for bad in ("1.5", "-2", "３", "１２"):
            with self.assertRaises(ValueError, msg=bad):
                choreo_steps.parse_steps(bad)

    # {"責務":{"test_non_string_raises":"文字列でない入力が TypeError になることを確かめる"}}
    def test_non_string_raises(self):
        with self.assertRaises(TypeError):
            choreo_steps.parse_steps(["1", "ターン"])
        with self.assertRaises(TypeError):
            choreo_steps.parse_steps(None)


if __name__ == "__main__":
    unittest.main()
