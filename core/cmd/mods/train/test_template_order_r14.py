# 雛形の一覧の名前順の並べ替え（U4140）の試験。
# 正しい例（既定の雛形の一覧と任意の一覧）、重複の例、不正入力を確かめる。
# {"責務":{"test_template_order_r14":"template_order.sorted_template_names の並べ替えと、重複・不正入力の例外を確かめる"},
#  "処理":["既定の雛形の一覧が templates.TEMPLATES の名前の Unicode 順になることを確かめる","任意の一覧を並べ、引数の list が変わらないことを確かめる","重複と文字列以外の名前で ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダも使わない）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import template_order  # noqa: E402
import templates  # noqa: E402


# {"責務":{"TemplateOrderTest":"雛形の名前順の並べ替えの試験をまとめる"},
#  "処理":["正しい並べ替えを確かめる","重複と不正入力の例外を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
class TemplateOrderTest(unittest.TestCase):

    # {"責務":{"test_default_is_sorted_names":"省略時は templates.TEMPLATES の名前を Unicode 順にした一覧が返ることを確かめる"},
    #  "処理":["既定の結果と、TEMPLATES の鍵を sorted した結果を比べる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{}}
    def test_default_is_sorted_names(self):
        result = template_order.sorted_template_names()
        self.assertEqual(result, sorted(templates.TEMPLATES.keys()))
        self.assertEqual(len(result), len(set(result)))

    # {"責務":{"test_sorts_given_names":"任意の一覧が Unicode 順に並び、引数の list は変わらないことを確かめる"},
    #  "処理":["五十音に近い名前を並べて順序を比べる","元の list の順序が変わっていないことを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{}}
    def test_sorts_given_names(self):
        given = ["報告書", "議事録", "あいさつ", "ABC"]
        result = template_order.sorted_template_names(given)
        self.assertEqual(result, ["ABC", "あいさつ", "報告書", "議事録"])
        self.assertEqual(given, ["報告書", "議事録", "あいさつ", "ABC"])

    # {"責務":{"test_empty_list":"空の一覧では空の list が返ることを確かめる"},
    #  "処理":["空の一覧を渡して結果が空であることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{}}
    def test_empty_list(self):
        self.assertEqual(template_order.sorted_template_names([]), [])

    # {"責務":{"test_duplicate_raises":"同じ名前が二つあると ValueError になることを確かめる"},
    #  "処理":["重複を含む一覧を渡して ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"期待される例外"}}
    def test_duplicate_raises(self):
        with self.assertRaises(ValueError):
            template_order.sorted_template_names(["議事録", "報告書", "議事録"])

    # {"責務":{"test_non_str_raises":"文字列でない名前で ValueError になることを確かめる"},
    #  "処理":["数を含む一覧を渡して ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"期待される例外"}}
    def test_non_str_raises(self):
        with self.assertRaises(ValueError):
            template_order.sorted_template_names(["議事録", 3])


if __name__ == "__main__":
    unittest.main()
