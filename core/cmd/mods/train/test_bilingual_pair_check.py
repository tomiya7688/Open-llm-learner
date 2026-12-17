# bilingual_pair_check の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"片方だけ空の組の列挙、両方空の扱い、空の列・不正な型・組の形を試験する"}}
import unittest

from bilingual_pair_check import bilingual_pair_check


class BilingualPairCheckTest(unittest.TestCase):
    # {"責務":{"BilingualPairCheckTest":"bilingual_pair_check の正常・壊れた・空の入力を試験する"}}

    # 正常な例: 両方そろった組だけなら ok を真とし、列挙は空
    def test_complete_pairs_pass(self):
        result = bilingual_pair_check([("hello", "こんにちは"), ["cat", "猫"]])
        self.assertEqual(result, {"ok": True, "mismatched": []})

    # 壊れた例: 片方だけ空の組を位置で列挙する（両方空の組と空白だけの組も扱う）
    def test_one_sided_empty_pairs_are_listed(self):
        result = bilingual_pair_check([("a", "b"), ("c", ""), ("", ""), ("d", "   ")])
        self.assertFalse(result["ok"])
        self.assertEqual(result["mismatched"], [1, 3])

    # 壊れた例: 組が 2 要素でなければ ValueError
    def test_pair_with_wrong_length_raises_value_error(self):
        with self.assertRaises(ValueError):
            bilingual_pair_check([("a", "b", "c")])

    # 空の列は ValueError
    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            bilingual_pair_check([])

    # 不正な型（要素が文字列でない）は TypeError
    def test_non_string_member_raises_type_error(self):
        with self.assertRaises(TypeError):
            bilingual_pair_check([("a", 1)])


if __name__ == "__main__":
    unittest.main()
