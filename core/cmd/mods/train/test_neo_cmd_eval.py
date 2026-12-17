# neo_cmd_eval の試験。「差あり」「保留」の行と、他の値や型違いの拒否を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_cmd_eval import eval_line


# {"責務":{"EvalLineTest":"eval_line の判定の行と、不正な判定値の拒否を確かめる"},
#  "処理":["「差あり」と「保留」がそれぞれ「判定: 」の行になることを確かめる","他の文字列・verdict の欠け・型違いが例外になることを確かめる"]}
class EvalLineTest(unittest.TestCase):
    # 正常: 「差あり」は「判定: 差あり」になる
    def test_difference_line(self):
        self.assertEqual(eval_line({"verdict": "差あり"}), "判定: 差あり")

    # 正常: 「保留」は「判定: 保留」になる
    def test_hold_line(self):
        self.assertEqual(eval_line({"verdict": "保留"}), "判定: 保留")

    # 拒否: 定められていない判定値は ValueError になる
    def test_unknown_verdict_is_rejected(self):
        with self.assertRaises(ValueError):
            eval_line({"verdict": "同じ"})
        with self.assertRaises(ValueError):
            eval_line({"verdict": " 差あり "})

    # 拒否: verdict が無いと ValueError になる
    def test_missing_verdict_is_rejected(self):
        with self.assertRaises(ValueError):
            eval_line({})

    # 拒否: verdict が str でない時、または結果が辞書でない時は TypeError になる
    def test_wrong_types_are_rejected(self):
        with self.assertRaises(TypeError):
            eval_line({"verdict": 1})
        with self.assertRaises(TypeError):
            eval_line("差あり")


if __name__ == "__main__":
    unittest.main()
