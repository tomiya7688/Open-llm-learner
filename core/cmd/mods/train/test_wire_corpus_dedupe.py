"""wire_corpus_dedupe.run の正常系と入力の誤りを確かめる単体試験です。"""

import unittest

import wire_corpus_dedupe


class WireCorpusDedupeTest(unittest.TestCase):
    # 正常系: 重複と空白だけの行を除き、出現順を保った結果を result に入れる
    def test_run_dedupes_lines_in_order(self):
        params = {"lines": ["a", "", "b", "a", "   ", "c", "b"]}
        self.assertEqual(wire_corpus_dedupe.run(params), {"result": ["a", "b", "c"]})

    # 正常系: 空の list は空の result になる
    def test_run_accepts_empty_list(self):
        self.assertEqual(wire_corpus_dedupe.run({"lines": []}), {"result": []})

    # 必須キーの欠落: lines が無ければ ValueError になる
    def test_run_missing_lines_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_corpus_dedupe.run({})

    # dict でない入力: list を渡すと TypeError になる
    def test_run_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_corpus_dedupe.run(["a", "b"])

    # 補足: 行の型が誤っていれば dedupe_lines の ValueError をそのまま伝える
    def test_run_propagates_element_type_error(self):
        with self.assertRaises(ValueError):
            wire_corpus_dedupe.run({"lines": ["a", 1]})


if __name__ == "__main__":
    unittest.main()
