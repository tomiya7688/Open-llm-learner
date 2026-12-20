# wire_doc_search の試験。OP_NAME、正常系、入力の検査、入力の非変更を確かめる。

import copy
import unittest

import wire_doc_search


# {"責務": "wire_doc_search の run と OP_NAME を、正常系と異常系の両方から確かめる", "処理": "テスト用の文書一覧を用意し、各ケースで run を呼んで結果や例外を確かめる", "フィールド": "なし", "副作用": "なし", "エラー": "なし（失敗はアサーションで報告する）", "補足": "unittest の標準機能だけを使う"}
class TestWireDocSearch(unittest.TestCase):

    # 試験で使う文書の一覧（{name, text} の形）
    def _docs(self):
        # 検索の結果が分かるように、語の位置を決めた文書を返す
        return [
            {"name": "a.txt", "text": "最初の行\nTomiya の メモ\n最後の行"},
            {"name": "b.txt", "text": "Python tips\nno match here"},
        ]

    # OP_NAME の値が仕様どおりかを確かめる
    def test_op_name(self):
        self.assertEqual(wire_doc_search.OP_NAME, "utility_doc_search_op")

    # 正常な入力で、results キーを持つ辞書が返るかを確かめる
    def test_normal_call_returns_results(self):
        out = wire_doc_search.run({"docs": self._docs(), "query": "tomiya"})
        self.assertIsInstance(out, dict)
        self.assertIn("results", out)
        self.assertEqual(len(out["results"]), 1)
        hit = out["results"][0]
        self.assertEqual(hit["name"], "a.txt")
        self.assertEqual(hit["line_no"], 2)
        self.assertEqual(hit["context"], {"before": "最初の行", "after": "最後の行"})

    # 辞書以外の入力で TypeError になるかを確かめる
    def test_non_dict_raises_type_error(self):
        for bad in (None, [], "docs", 1):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire_doc_search.run(bad)

    # query が無い時に ValueError になるかを確かめる
    def test_missing_query_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_doc_search.run({"docs": self._docs()})

    # docs が無い時に ValueError になるかを確かめる
    def test_missing_docs_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_doc_search.run({"query": "python"})

    # 入力の辞書と文書の中身が、run の前後で変わらないかを確かめる
    def test_input_not_mutated(self):
        params = {"docs": self._docs(), "query": "  Python  "}
        before = copy.deepcopy(params)
        wire_doc_search.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
