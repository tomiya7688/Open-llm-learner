# 検索用の語句の正規化（search_normalize.normalize_term）と、その op（utility_search_normalize）の試験。標準ライブラリの unittest だけを使う。
# 全角半角・大文字小文字・空白・空の入力・不正な型を確かめる。
# {"責務":{"test_search_normalize":"語句の正規化の部品と op を、全角半角・大小・空白・空・不正入力の各場合で試験する"},
#  "処理":["部品を直接呼び、正規化の結果を確かめる","不正な型を一件ずつ渡し、ValueError になることを確かめる","op を呼び、部品と同じ結果と、不正な型で trainer.InputError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops9  # noqa: E402
import search_normalize  # noqa: E402
import trainer  # noqa: E402


# SearchNormalizeTest
# {"責務":"語句の正規化の部品と op の結果・不正入力を検査する","処理":"各テストが入力を組み、戻り値または例外を確かめる","副作用":"なし","補足":"実行は cd core/cmd/mods/train && python3 -m unittest test_search_normalize -q。"}
class SearchNormalizeTest(unittest.TestCase):

    # 全角の英数字と記号が NFKC で半角になることを確かめる。
    def test_fullwidth_to_halfwidth(self):
        self.assertEqual(search_normalize.normalize_term("ＡＢＣ１２３"), "abc123")
        self.assertEqual(search_normalize.normalize_term("！？（）"), "!?()")

    # 半角カナが全角カナになることを確かめる（NFKC の統一）。
    def test_halfwidth_kana_to_fullwidth(self):
        self.assertEqual(search_normalize.normalize_term("ｶﾀｶﾅ"), "カタカナ")

    # 大文字は小文字になり、既に小文字のものは変わらないことを確かめる。
    def test_lowercase(self):
        self.assertEqual(search_normalize.normalize_term("Python"), "python")
        self.assertEqual(search_normalize.normalize_term("ＰＹＴＨＯＮ"), "python")
        self.assertEqual(search_normalize.normalize_term("python"), "python")

    # 前後の空白と連続の空白（全角の空白を含む）が半角空白 1 つになることを確かめる。
    def test_whitespace_collapsed(self):
        self.assertEqual(search_normalize.normalize_term("  猫   犬  "), "猫 犬")
        self.assertEqual(search_normalize.normalize_term("猫\t\n犬"), "猫 犬")
        self.assertEqual(search_normalize.normalize_term("猫　　犬"), "猫 犬")

    # 空文字と空白だけの入力は空文字を返すことを確かめる。
    def test_empty_and_blank(self):
        self.assertEqual(search_normalize.normalize_term(""), "")
        self.assertEqual(search_normalize.normalize_term("   "), "")
        self.assertEqual(search_normalize.normalize_term("\u3000\t"), "")

    # str 以外（数・None・bytes・列・bool）が ValueError になることを確かめる。
    def test_rejects_non_str(self):
        bad_values = [1, None, b"abc", ["猫"], True, 1.5]
        for value in bad_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    search_normalize.normalize_term(value)

    # op の結果が部品と同じであり、text が無い・str でない時は trainer.InputError になることを確かめる。
    def test_op_matches_part_and_rejects_bad_input(self):
        result = assist_ops9.utility_search_normalize_op({"text": "ＡＢＣ　猫"})
        self.assertEqual(result, {"text": search_normalize.normalize_term("ＡＢＣ　猫")})
        self.assertEqual(result, {"text": "abc 猫"})
        for req in [{"text": 1}, {"text": None}, {}]:
            with self.subTest(req=req):
                with self.assertRaises(trainer.InputError):
                    assist_ops9.utility_search_normalize_op(req)

    # op の名前が OPS に登録されていることを確かめる。
    def test_op_registered(self):
        self.assertIs(assist_ops9.OPS["utility_search_normalize"], assist_ops9.utility_search_normalize_op)


if __name__ == "__main__":
    unittest.main()
