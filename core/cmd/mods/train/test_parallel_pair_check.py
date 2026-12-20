# parallel_pair_check（D08）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"対訳の組の検査（空・長さ比・重複・型不正）を試験する"}}
import unittest

from parallel_pair_check import check_pairs


class CheckPairsTest(unittest.TestCase):
    # {"責務":{"CheckPairsTest":"check_pairs の正常な入力と問題の検出、拒否する引数を試験する"}}

    # 試験名: 問題のない組は空のリストを返す
    def test_valid_pairs_return_empty_list(self):
        # 長さ比が上限内で、重複のない組だけなら問題はない
        pairs = [("こんにちは", "Hello"), ("ありがとう", "Thank you")]
        self.assertEqual(check_pairs(pairs), [])

    # 試験名: 空の列は問題なしとする
    def test_empty_list_returns_empty_list(self):
        self.assertEqual(check_pairs([]), [])

    # 試験名: 空白だけの原文と訳文は空として指摘される
    def test_blank_source_and_target_are_reported(self):
        # 前後の空白を除くと空になる文は、空として指摘する
        problems = check_pairs([("   ", "abc"), ("abc", "\t\n")])
        self.assertEqual(len(problems), 2)
        self.assertIn("1 件目: 原文が空です", problems[0])
        self.assertIn("2 件目: 訳文が空です", problems[1])

    # 試験名: 空の組は長さ比を検査しない
    def test_empty_side_skips_ratio_check(self):
        # 片方が空のとき比は計算できないので、空の指摘だけになる
        problems = check_pairs([("", "とても長い訳文がここに入っています")])
        self.assertEqual(len(problems), 1)
        self.assertIn("原文が空です", problems[0])

    # 試験名: 長さ比が上限を超えた組は指摘される
    def test_ratio_over_limit_is_reported(self):
        # 長さ比は 10/2 = 5.0 で、既定の上限 4.0 を超える
        problems = check_pairs([("ab", "abcdefghij")])
        self.assertEqual(len(problems), 1)
        self.assertIn("長さ比", problems[0])
        self.assertIn("1 件目", problems[0])

    # 試験名: 長さ比が上限ちょうどなら指摘しない
    def test_ratio_equal_to_limit_is_allowed(self):
        # 長さ比が 4.0 ちょうどは上限以下なので問題にしない
        self.assertEqual(check_pairs([("ab", "abcdefgh")]), [])

    # 試験名: 上限を指定すると既定と違う判定になる
    def test_custom_max_ratio_is_applied(self):
        # 上限を 2.0 にすると、長さ比 3.0 の組は指摘される
        pairs = [("abc", "abcdefghi")]
        self.assertEqual(check_pairs(pairs), [])
        self.assertEqual(len(check_pairs(pairs, max_ratio=2.0)), 1)

    # 試験名: 同じ組が重複していれば後の出現を指摘する
    def test_duplicate_pair_is_reported(self):
        # 二件目の組は一件目と同じなので、重複として指摘する
        problems = check_pairs([("猫", "cat"), ("犬", "dog"), ("猫", "cat")])
        self.assertEqual(len(problems), 1)
        self.assertIn("3 件目", problems[0])
        self.assertIn("1 件目", problems[0])
        self.assertIn("重複", problems[0])

    # 試験名: 前後の空白だけが違う組も重複として扱う
    def test_duplicate_ignores_surrounding_spaces(self):
        # 比較は前後の空白を除いた形で行うので、空白だけの違いは重複になる
        problems = check_pairs([("猫", "cat"), (" 猫 ", " cat")])
        self.assertEqual(len(problems), 1)
        self.assertIn("重複", problems[0])

    # 試験名: 原文だけが同じ組は重複にしない
    def test_same_source_with_different_target_is_not_duplicate(self):
        # 組として同じでなければ、原文が同じでも重複ではない
        # 訳文は長さ比 4.0 に収まる "cats" にして、比の指摘が混ざらないようにする
        self.assertEqual(check_pairs([("猫", "cat"), ("猫", "cats")]), [])

    # 試験名: 一つの組から複数の問題が出ることがある
    def test_one_pair_can_yield_multiple_problems(self):
        # 空の組は空の指摘だけになり、重複の対象にもならない
        problems = check_pairs([("", ""), ("", "")])
        self.assertEqual(len(problems), 4)

    # 試験名: pairs が列でなければ拒否する
    def test_non_list_pairs_raises(self):
        # 文字列や辞書は組の並びとして扱えないので拒否する
        with self.assertRaises(ValueError):
            check_pairs("abc")
        with self.assertRaises(ValueError):
            check_pairs({"a": "b"})
        with self.assertRaises(ValueError):
            check_pairs(None)

    # 試験名: 組の形や要素の型が不正なら拒否する
    def test_malformed_pair_raises(self):
        # 二要素でない組、文字列でない要素は拒否する
        with self.assertRaises(ValueError):
            check_pairs([("only one",)])
        with self.assertRaises(ValueError):
            check_pairs([("a", "b", "c")])
        with self.assertRaises(ValueError):
            check_pairs([("a", 1)])
        with self.assertRaises(ValueError):
            check_pairs(["ab"])

    # 試験名: max_ratio が数でない、または範囲外なら拒否する
    def test_invalid_max_ratio_raises(self):
        # bool・文字列・1 未満・無限大・NaN は拒否する
        with self.assertRaises(ValueError):
            check_pairs([], max_ratio=True)
        with self.assertRaises(ValueError):
            check_pairs([], max_ratio="4.0")
        with self.assertRaises(ValueError):
            check_pairs([], max_ratio=0.5)
        with self.assertRaises(ValueError):
            check_pairs([], max_ratio=float("inf"))
        with self.assertRaises(ValueError):
            check_pairs([], max_ratio=float("nan"))


if __name__ == "__main__":
    unittest.main()
