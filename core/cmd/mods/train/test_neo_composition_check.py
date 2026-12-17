# neo_composition_check の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_composition_check import check_composition


# {"責務":{"CheckCompositionTest":"check_composition の正常・不正・空の入力を確かめる"},
#  "処理":["正常な構成が ok になることを確かめる","未知の文字や最後の層の誤りが問題になることを確かめる","空や空白だけが問題になることを確かめる","型違いが TypeError になることを確かめる"]}
class CheckCompositionTest(unittest.TestCase):
    # 正常: G か A で終わる構成は問題が無い
    def test_valid_composition_is_ok(self):
        result = check_composition("M W G")
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 正常: 1 語に詰めた構成や、A で終わる構成も問題が無い
    def test_valid_single_word_and_a_ending(self):
        self.assertTrue(check_composition("MWGSA")["ok"])
        self.assertTrue(check_composition("S M S A")["ok"])

    # 不正: 未知の文字は問題になり、その文字を含む説明が出る
    def test_unknown_character_is_problem(self):
        result = check_composition("M X G")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("X", result["problems"][0])

    # 不正: 最後の層が G でも A でもないと問題になる
    def test_last_layer_must_be_g_or_a(self):
        result = check_composition("M M S")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 不正: 未知の文字と最後の層の誤りは両方とも報告する
    def test_multiple_problems_are_all_reported(self):
        result = check_composition("X M")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 空: 空文字列は問題になる
    def test_empty_string_is_problem(self):
        result = check_composition("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 空: 空白だけの文字列も層が無いので問題になる
    def test_whitespace_only_is_problem(self):
        result = check_composition("   ")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 型違い: 文字列でない入力は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_composition(None)
        with self.assertRaises(TypeError):
            check_composition(["M", "G"])


if __name__ == "__main__":
    unittest.main()
