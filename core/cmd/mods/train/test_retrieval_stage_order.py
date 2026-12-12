# 検索段の並び順の試験（U678）。得点の降順で並び、同点は id の昇順で安定することを、bm25 と embed の両方で確かめる。
# {"責務":{"module":"search_stage の結果が得点の降順に並び、同点は id の昇順になることを、bm25 と embed の両方で確かめる"},
#  "処理":["同点の文書（同じ本文）を含む embed の索引を、id の昇順と違う順で作る","結果の得点が降順であることを確かめる","同点が id の昇順で並ぶことを確かめる（挿入順ではないこと）","同点が切り口をまたぐ時も、id の昇順で先頭 k 件を選ぶことを確かめる","bm25 でも同じ規則になることを確かめる"],
#  "補足":"id は文字列の順（\"10\" は \"2\" より前）で比べる。同点の切り口の扱いは retrieval_stage.py の補足を参照"}
import json
import os
import tempfile
import unittest

import bm25
import embed_search
import retrieval_stage

# 同じ本文の 3 件（id は c・a・b の順に書く）と、別の本文 1 件
TIED = "red car"
EMBED_ROWS = [("c", TIED), ("a", TIED), ("b", TIED), ("z", "a cat on a mat")]


# {"責務":{"_embed_index":"同点を含む embed の索引を一時フォルダに作る"},
#  "戻り値":"embed の索引フォルダ","副作用":"一時フォルダに索引を書く"}
def _embed_index():
    d = tempfile.mkdtemp()
    jl = os.path.join(d, "docs.jsonl")
    with open(jl, "w", encoding="utf-8") as f:
        for doc_id, text in EMBED_ROWS:
            f.write(json.dumps({"id": doc_id, "text": text}) + "\n")
    out = os.path.join(d, "embed")
    embed_search.embed_build({"dataset": jl, "out_dir": out})
    return out


# {"責務":{"_bm25_index":"同じ本文の文書を含む bm25 の索引を一時フォルダに作る"},
#  "戻り値":"bm25 の索引フォルダ","副作用":"一時フォルダに索引を書く"}
def _bm25_index():
    d = tempfile.mkdtemp()
    txt = os.path.join(d, "docs.txt")
    with open(txt, "w", encoding="utf-8") as f:
        f.write("\n".join([TIED, TIED, "a cat on a mat", TIED]) + "\n")
    out = os.path.join(d, "bm25")
    bm25.bm25_build({"dataset": txt, "out_dir": out})
    return out


class RetrievalStageOrderTest(unittest.TestCase):
    # {"責務":{"RetrievalStageOrderTest":"検索段の並び順（得点の降順・同点は id の昇順）を確かめる"}}

    def test_scores_are_non_increasing(self):
        for kind, d in (("embed", _embed_index()), ("bm25", _bm25_index())):
            with self.subTest(kind=kind):
                res = retrieval_stage.search_stage(kind, d, "red car cat", 5)["results"]
                scores = [r["score"] for r in res]
                self.assertEqual(scores, sorted(scores, reverse=True))

    def test_ties_are_ordered_by_id_not_insertion(self):
        # 挿入順は c・a・b だが、同点は id の昇順（a・b・c）で並ぶ
        res = retrieval_stage.search_stage("embed", _embed_index(), TIED, 3)["results"]
        self.assertEqual([r["id"] for r in res], ["a", "b", "c"])
        self.assertEqual(res[0]["score"], res[1]["score"])
        self.assertEqual(res[1]["score"], res[2]["score"])

    def test_tie_at_cutoff_picks_smallest_ids(self):
        # 同点が 3 件あり k=2 なら、挿入順の c・a ではなく id の小さい a・b を返す
        res = retrieval_stage.search_stage("embed", _embed_index(), TIED, 2)["results"]
        self.assertEqual([r["id"] for r in res], ["a", "b"])

    def test_bm25_ties_are_ordered_by_id(self):
        # bm25 の id は文書の番号（文字列）。同点（0・1・3）は id の昇順で並ぶ
        res = retrieval_stage.search_stage("bm25", _bm25_index(), TIED, 3)["results"]
        self.assertEqual([r["id"] for r in res], ["0", "1", "3"])

    def test_sort_helper_orders_by_score_then_id(self):
        items = [{"id": "b", "score": 1.0}, {"id": "a", "score": 1.0}, {"id": "c", "score": 2.0}]
        self.assertEqual([r["id"] for r in retrieval_stage._sort_results(items)], ["c", "a", "b"])


if __name__ == "__main__":
    unittest.main()
