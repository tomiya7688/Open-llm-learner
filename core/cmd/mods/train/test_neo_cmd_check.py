# neo_cmd_check の試験。問題なしと問題ありの行、形の違いと矛盾の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_cmd_check import check_lines


# {"責務":{"CheckLinesTest":"check_lines の表示行と、形が違う・矛盾する検査結果の拒否を確かめる"},
#  "処理":["ok なら「問題なし」の 1 行になることを確かめる","問題がある時は問題ごとの行になることを確かめる","キーの欠け・型違い・ok と問題の矛盾が例外になることを確かめる"]}
class CheckLinesTest(unittest.TestCase):
    # 正常: ok が True なら「検査: 問題なし」の 1 行だけ
    def test_ok_gives_single_line(self):
        self.assertEqual(check_lines({"ok": True, "problems": []}), ["検査: 問題なし"])

    # 正常: 問題が二つあれば、問題ごとに 1 行ずつ並ぶ
    def test_problems_give_one_line_each(self):
        lines = check_lines({"ok": False, "problems": ["手法が未登録", "段階が空"]})
        self.assertEqual(lines, ["検査: 問題: 手法が未登録", "検査: 問題: 段階が空"])

    # 拒否: ok が bool でない、または problems が list でないと ValueError になる
    def test_wrong_shape_is_rejected(self):
        with self.assertRaises(ValueError):
            check_lines({"ok": "yes", "problems": []})
        with self.assertRaises(ValueError):
            check_lines({"ok": True, "problems": "x"})

    # 拒否: ok と問題の有無が食い違うと ValueError になる
    def test_contradiction_is_rejected(self):
        with self.assertRaises(ValueError):
            check_lines({"ok": True, "problems": ["x"]})
        with self.assertRaises(ValueError):
            check_lines({"ok": False, "problems": []})

    # 拒否: 結果が辞書でない時は TypeError になる
    def test_non_dict_is_rejected(self):
        with self.assertRaises(TypeError):
            check_lines(["ok"])


if __name__ == "__main__":
    unittest.main()
