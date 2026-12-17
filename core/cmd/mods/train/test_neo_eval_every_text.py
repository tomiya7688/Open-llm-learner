"""neo_eval_every_text の試験。"""

import unittest

from neo_eval_every_text import eval_every_line


# {
#   "責務": "eval_every_line の正常系と拒否系を検査する",
#   "処理": "表示の確認、every が total を超える場合、範囲外、型違い（bool を含む）を個別に確かめる"
# }
class EvalEveryLineTest(unittest.TestCase):

    # {"責務": "評価間隔と総歩数の表示行を確かめる"}
    def test_formats_line(self):
        self.assertEqual(eval_every_line(100, 1000), "評価: 100 歩ごと（全 1000 歩）")
        self.assertEqual(eval_every_line(5, 5), "評価: 5 歩ごと（全 5 歩）")

    # {"責務": "every が total を超える場合と1未満を ValueError で拒否することを確かめる"}
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            eval_every_line(2000, 1000)
        with self.assertRaises(ValueError):
            eval_every_line(0, 10)
        with self.assertRaises(ValueError):
            eval_every_line(10, 0)

    # {"責務": "型違い（bool を含む）を TypeError で拒否することを確かめる"}
    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            eval_every_line(True, 10)
        with self.assertRaises(TypeError):
            eval_every_line("10", 10)


if __name__ == "__main__":
    unittest.main()
