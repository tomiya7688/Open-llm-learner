# 検索段の拒否入力と結果の形の試験（U674）。未知の kind・空の query・範囲外の k・無い index_dir を拒否し、結果の各要素が id と score を持つことを確かめる。
# {"責務":{"module":"search_stage の拒否入力と、結果の形（各要素の id と score、件数の上限）を確かめる"},
#  "処理":["bm25 と embed の小さな索引を作る","未知の kind・空や空白だけの query・範囲外の k・無い index_dir・文字列でない index_dir を拒否するか確かめる","結果の各要素が id（文字列）と score（数）だけを持ち、件数が k 以内であることを確かめる"],
#  "補足":"U666 の試験（test_retrieval_stage.py）とは別に、拒否の種類と結果の形を重ねて確かめる"}
import json
import os
import tempfile
import unittest

import bm25
import embed_search
import retrieval_stage

DOCS = ["the cat sat on the soft mat", "a dog barked at the mailman", "the engine of the red car started",
        "a small cat chased a red ball"]


# {"責務":{"_indexes":"小さな文書集合から bm25 と embed の索引を一時フォルダに作る"},
#  "戻り値":"bm25 の索引フォルダと embed の索引フォルダ","副作用":"一時フォルダに索引を書く"}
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


class RetrievalStageShapeTest(unittest.TestCase):
    # {"責務":{"RetrievalStageShapeTest":"検索段の拒否入力と結果の形を確かめる"}}

    def test_unknown_kind_is_refused(self):
        b, e = _indexes()
        for kind in ("faiss", "", "BM25", None, 1):
            for d in (b, e):
                with self.subTest(kind=kind):
                    with self.assertRaises(ValueError):
                        retrieval_stage.search_stage(kind, d, "cat", 2)

    def test_empty_query_is_refused(self):
        b, e = _indexes()
        for query in ("", "   ", "\n\t", None, 3):
            for kind, d in (("bm25", b), ("embed", e)):
                with self.subTest(kind=kind, query=query):
                    with self.assertRaises(ValueError):
                        retrieval_stage.search_stage(kind, d, query, 2)

    def test_out_of_range_k_is_refused(self):
        b, e = _indexes()
        for k in (0, -1, 51, 1.0, None, "2", True):
            for kind, d in (("bm25", b), ("embed", e)):
                with self.subTest(kind=kind, k=k):
                    with self.assertRaises(ValueError):
                        retrieval_stage.search_stage(kind, d, "cat", k)

    def test_missing_index_dir_is_refused(self):
        b, _ = _indexes()
        d = tempfile.mkdtemp()
        f = os.path.join(d, "a-file.txt")
        open(f, "w", encoding="utf-8").close()
        for kind in ("bm25", "embed"):
            for bad in (os.path.join(d, "no-such-dir"), f, "", None, 5):
                with self.subTest(kind=kind, index_dir=bad):
                    with self.assertRaises(ValueError):
                        retrieval_stage.search_stage(kind, bad, "cat", 2)
        self.assertTrue(os.path.isdir(b))

    def test_each_result_has_id_and_score(self):
        b, e = _indexes()
        for kind, d in (("bm25", b), ("embed", e)):
            with self.subTest(kind=kind):
                res = retrieval_stage.search_stage(kind, d, "cat red", 3)
                self.assertEqual(set(res), {"results"})
                for r in res["results"]:
                    self.assertEqual(set(r), {"id", "score"})
                    self.assertIsInstance(r["id"], str)
                    self.assertIsInstance(r["score"], float)
                    self.assertNotIsInstance(r["score"], bool)

    def test_result_count_is_within_k_and_bounded_by_docs(self):
        b, e = _indexes()
        self.assertLessEqual(len(retrieval_stage.search_stage("embed", e, "cat", 2)["results"]), 2)
        # embed は文書数（4 件）を超えて返さない
        self.assertLessEqual(len(retrieval_stage.search_stage("embed", e, "cat", 50)["results"]), len(DOCS))
        # bm25 は件数の上限（20）で丸める。k が 30 でも 20 を超えない
        self.assertLessEqual(len(retrieval_stage.search_stage("bm25", b, "cat", 30)["results"]), bm25.MAX_TOP_K)

    def test_ids_are_document_numbers_for_bm25(self):
        b, _ = _indexes()
        res = retrieval_stage.search_stage("bm25", b, "cat", 5)["results"]
        self.assertTrue(res)
        for r in res:
            self.assertIn(r["id"], {str(i) for i in range(len(DOCS))})


if __name__ == "__main__":
    unittest.main()
