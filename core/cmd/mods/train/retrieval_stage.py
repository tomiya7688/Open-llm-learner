# 合成処理の検索段。BM25 と埋め込み検索を同じ形で差し替えて呼ぶ。
# {"責務":{"module":"合成処理（規則→分類→検索→ranker→テンプレート）の検索段で、bm25 と embed のどちらかを選び {id, score} の一覧で返す"},
#  "処理":["kind で既存の検索関数を選ぶ","戻り値を id と score の一覧に揃える"],
#  "補足":"合成処理の成果物（U654）への接続は未実装。bm25 の id は文書の番号を文字列にしたもの。"}
import os

import bm25
import embed_search

KINDS = ("bm25", "embed")
MIN_K = 1
MAX_K = 50


# {"責務":{"search_stage":"検索段の方式（bm25 か embed）を選んで検索し、{id, score} の一覧を返す"},
#  "処理":["kind・query・k・index_dir を検めて不正なら拒否する","bm25 は bm25_search（k は 20 まで）、embed は embed_search を呼ぶ","id と score の一覧に揃える"],
#  "引数":{"kind":"bm25 か embed","index_dir":"検索の成果物があるフォルダ","query":"検索語（空は不可）","k":"返す件数（1 から 50）"},
#  "戻り値":{"results":"id（文字列）と score の一覧（得点の高い順）"},
#  "エラー":"kind が未知・query が空・k が範囲外・index_dir が無いなら ValueError"}
def search_stage(kind, index_dir, query, k):
    if kind not in KINDS:
        raise ValueError("kind は bm25 か embed にしてください")
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query を入れてください")
    if isinstance(k, bool) or not isinstance(k, int) or not MIN_K <= k <= MAX_K:
        raise ValueError("k は 1 から 50 の整数にしてください")
    if not isinstance(index_dir, str) or not os.path.isdir(index_dir):
        raise ValueError("index_dir が見つかりません")
    if kind == "bm25":
        # bm25 の top_k 上限（20）を超える分は丸める
        res = bm25.bm25_search({"model_dir": index_dir, "query": query,
                                "top_k": min(k, bm25.MAX_TOP_K)})["results"]
        return {"results": [{"id": str(r["doc"]), "score": r["score"]} for r in res]}
    res = embed_search.embed_search({"model_dir": index_dir, "query": query, "k": k})["results"]
    return {"results": [{"id": str(r["id"]), "score": r["score"]} for r in res]}
