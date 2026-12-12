# 合成処理の検索段の試験。方式の差し替え・未知の方式の拒否・入力範囲の拒否を確かめる。
# {"責務":{"module":"search_stage が bm25 と embed で同じ形を返し、不正な入力を拒否することを確かめる"},
#  "処理":["小さな文書集合で両方の索引を作る","結果の形を比べる","不正な kind・query・k を拒否するか確かめる"]}
import json
import os
import tempfile
import unittest

import bm25
import embed_search
import retrieval_stage

DOCS = ["the cat sat on the soft mat", "a dog barked at the mailman", "the engine of the red car started"]


# {"責務":{"_indexes":"小さな文書集合から bm25 と embed の索引を作る"},
#  "戻り値":"bm25 の索引フォルダと embed の索引フォルダ"}
def _indexes():
    d = tempfile.mkdtemp()
    txt = os.path.join(d, "docs.txt")
    with open(txt, "w", encoding="utf-8") as f:
        f.write("\n".join(DOCS) + "\n")
    jl = os.path.join(d, "docs.jsonl")
    with open(jl, "w", encoding="utf-8") as f:
        for i, t in enumerate(DOCS):
            f.write(json.dumps({"id": str(i), "text": t}) + "\n")
    b = os.path.join(d, "bm25")
    e = os.path.join(d, "embed")
    bm25.bm25_build({"dataset": txt, "out_dir": b})
    embed_search.embed_build({"dataset": jl, "out_dir": e})
    return b, e


class RetrievalStageTest(unittest.TestCase):
    def test_both_kinds_return_same_shape(self):
        b, e = _indexes()
        for kind, d in (("bm25", b), ("embed", e)):
            res = retrieval_stage.search_stage(kind, d, "car engine", 2)["results"]
            self.assertTrue(res)
            self.assertLessEqual(len(res), 2)
            for r in res:
                self.assertEqual(set(r), {"id", "score"})
                self.assertIsInstance(r["id"], str)
                self.assertIsInstance(r["score"], float)
            self.assertEqual(res[0]["id"], "2")

    def test_rejects_unknown_kind(self):
        b, _ = _indexes()
        with self.assertRaises(ValueError):
            retrieval_stage.search_stage("faiss", b, "cat", 3)

    def test_rejects_empty_query_and_bad_k(self):
        b, e = _indexes()
        for kind, d in (("bm25", b), ("embed", e)):
            with self.assertRaises(ValueError):
                retrieval_stage.search_stage(kind, d, "  ", 3)
            for k in (0, 51, True, "3"):
                with self.assertRaises(ValueError):
                    retrieval_stage.search_stage(kind, d, "cat", k)
        with self.assertRaises(ValueError):
            retrieval_stage.search_stage("bm25", "/nonexistent-dir-x", "cat", 3)


if __name__ == "__main__":
    unittest.main()
