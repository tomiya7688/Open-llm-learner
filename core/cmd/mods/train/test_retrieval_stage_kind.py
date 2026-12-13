# 検索段の kind を spec から選ぶ処理（U814）の試験。
# {"責務":{"module":"resolve_kind・search_stage_from_spec と composite の search_kind を確かめる"}}
import os
import tempfile
import unittest

import bm25
import composite
import embed_search
import retrieval_stage

DOCS = ["the engine of the red car started", "a quiet blue lake", "fresh bread from the bakery"]


def _indexes():
    d = tempfile.mkdtemp()
    txt = os.path.join(d, "docs.txt")
    with open(txt, "w", encoding="utf-8") as f:
        f.write("\n".join(DOCS) + "\n")
    jl = os.path.join(d, "docs.jsonl")
    with open(jl, "w", encoding="utf-8") as f:
        for i, t in enumerate(DOCS):
            f.write('{"id": "d%d", "text": "%s"}\n' % (i, t))
    bm = os.path.join(d, "bm25")
    bm25.bm25_build({"dataset": txt, "out_dir": bm})
    em = os.path.join(d, "embed")
    embed_search.embed_build({"dataset": jl, "out_dir": em})
    return bm, em


class RetrievalStageKindTest(unittest.TestCase):
    def test_default_is_bm25(self):
        self.assertEqual(retrieval_stage.resolve_kind(None), "bm25")
        self.assertEqual(retrieval_stage.resolve_kind({}), "bm25")

    def test_select_and_unknown(self):
        self.assertEqual(retrieval_stage.resolve_kind({"kind": "embed"}), "embed")
        with self.assertRaises(ValueError):
            retrieval_stage.resolve_kind({"kind": "faiss"})
        with self.assertRaises(ValueError):
            retrieval_stage.resolve_kind("embed")

    def test_search_from_spec(self):
        bm, em = _indexes()
        a = retrieval_stage.search_stage_from_spec({"index_dir": bm, "k": 2}, "car engine")
        self.assertEqual(a, retrieval_stage.search_stage("bm25", bm, "car engine", 2))
        b = retrieval_stage.search_stage_from_spec({"kind": "embed", "index_dir": em, "k": 2}, "car engine")
        self.assertEqual(b, retrieval_stage.search_stage("embed", em, "car engine", 2))

    def test_composite_search_kind(self):
        bm, em = _indexes()
        out = composite.run_composite({"stages": [{"kind": "bm25", "index_dir": em, "k": 2,
                                                   "search_kind": "embed"}]}, "car engine")
        self.assertEqual(len(out["candidates"]), 2)
        self.assertTrue(out["candidates"][0].startswith("d"))
        base = composite.run_composite({"stages": [{"kind": "bm25", "index_dir": bm, "k": 1}]}, "car engine")
        self.assertEqual(base["candidates"], [DOCS[0]])
        with self.assertRaises(ValueError):
            composite.run_composite({"stages": [{"kind": "bm25", "index_dir": bm, "search_kind": "x"}]}, "q")


if __name__ == "__main__":
    unittest.main()
