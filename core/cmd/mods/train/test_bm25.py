# BM25 の試験。文書頻度と得点の順位、同点の順、空の検索語の拒否、成果物の読み直しを確かめる。
# {"責務":{"module":"bm25_build と bm25_search の動きと、入力の誤りの拒否を確かめる"},
#  "処理":["文書を作って成果物を作る","検索語で順位を確かめる","空の検索語や範囲外の値を拒否するか確かめる"]}
import os
import tempfile
import unittest

import bm25


def _make(lines):
    d = tempfile.mkdtemp()
    data = os.path.join(d, "docs.txt")
    with open(data, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    out = os.path.join(d, "model")
    bm25.bm25_build({"dataset": data, "out_dir": out})
    return out


class Bm25Test(unittest.TestCase):
    def test_rare_term_ranks_first(self):
        out = _make(["the cat sat", "the dog ran", "a rare zebra here", "the the the"])
        res = bm25.bm25_search({"model_dir": out, "query": "zebra"})["results"]
        self.assertEqual([r["doc"] for r in res], [2])
        res = bm25.bm25_search({"model_dir": out, "query": "the"})["results"]
        self.assertEqual(res[0]["doc"], 3)

    def test_ties_keep_document_order(self):
        out = _make(["cat", "cat", "dog"])
        res = bm25.bm25_search({"model_dir": out, "query": "cat"})["results"]
        self.assertEqual([r["doc"] for r in res], [0, 1])

    def test_unknown_term_returns_nothing(self):
        out = _make(["cat", "dog"])
        self.assertEqual(bm25.bm25_search({"model_dir": out, "query": "fish"})["results"], [])

    def test_text_is_returned(self):
        out = _make(["猫が好き", "犬が好き"])
        res = bm25.bm25_search({"model_dir": out, "query": "猫", "top_k": 1})["results"]
        self.assertEqual(res[0]["text"], "猫が好き")

    def test_bad_inputs_are_refused(self):
        out = _make(["cat"])
        for req in [{"query": ""}, {"query": "cat", "top_k": 0}, {"query": "cat", "top_k": 99},
                    {"query": "   "}, {"query": 3}]:
            with self.subTest(req=req), self.assertRaises(ValueError):
                bm25.bm25_search(dict(req, model_dir=out))

    def test_build_refuses_empty_or_bad_parameters(self):
        d = tempfile.mkdtemp()
        empty = os.path.join(d, "empty.txt")
        with open(empty, "w", encoding="utf-8") as f:
            f.write("\n\n")
        with self.assertRaises(ValueError):
            bm25.bm25_build({"dataset": empty, "out_dir": os.path.join(d, "m")})
        data = os.path.join(d, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("cat\n")
        with self.assertRaises(ValueError):
            bm25.bm25_build({"dataset": data, "out_dir": os.path.join(d, "m"), "b": 2})

    def test_artifact_is_reread(self):
        out = _make(["cat dog", "dog"])
        a = bm25.bm25_search({"model_dir": out, "query": "dog"})
        b = bm25.bm25_search({"model_dir": out, "query": "dog"})
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
