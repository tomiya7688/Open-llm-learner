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


# {"責務":{"_sort_results":"検索段の結果を、得点の降順に並べ、同点は id の昇順（文字列の順）で並べる"},
#  "引数":{"items":"{id, score} の辞書の一覧"},"戻り値":"並べ替えた新しい一覧"}
def _sort_results(items):
    return sorted(items, key=lambda r: (-r["score"], r["id"]))


# {"責務":{"search_stage":"検索段の方式（bm25 か embed）を選んで検索し、{id, score} の一覧を返す"},
#  "処理":["kind・query・k・index_dir を検めて不正なら拒否する","bm25 は bm25_search（件数は 20 まで）、embed は embed_search（件数は 50 まで）から候補を取る","id と score の一覧に揃える","得点の降順・同点は id の昇順に並べ、先頭 k 件を返す"],
#  "引数":{"kind":"bm25 か embed","index_dir":"検索の成果物があるフォルダ","query":"検索語（空は不可）","k":"返す件数（1 から 50）"},
#  "戻り値":{"results":"id（文字列）と score の一覧（得点の高い順、同点は id の昇順）"},
#  "エラー":"kind が未知・query が空・k が範囲外・index_dir が無いなら ValueError",
#  "補足":"同点が候補の切り口をまたぐと、候補の取り方（bm25 は 20 件、embed は 50 件まで）の内で順序が決まる。id は文字列の順（\"10\" は \"2\" より前）"}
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
        # bm25 の top_k 上限（20）を超える分は丸める。候補は上限まで取り、同点の順序を揃えてから k 件にする
        res = bm25.bm25_search({"model_dir": index_dir, "query": query,
                                "top_k": bm25.MAX_TOP_K})["results"]
        found = [{"id": str(r["doc"]), "score": r["score"]} for r in res]
    else:
        # 同点の切り口を正しく扱うため、embed は上限（50 件）まで候補を取ってから並べ直す
        res = embed_search.embed_search({"model_dir": index_dir, "query": query,
                                         "k": embed_search.MAX_K})["results"]
        found = [{"id": str(r["id"]), "score": r["score"]} for r in res]
    return {"results": _sort_results(found)[:k]}


# {"責務":{"resolve_kind":"検索段の設定（spec）から方式（bm25 か embed）を選ぶ"},
#  "引数":{"spec":"検索段の設定の辞書。省略（None）や kind 無しは既定の bm25"},
#  "戻り値":"bm25 か embed",
#  "エラー":"spec が辞書でない、kind が未知なら ValueError"}
def resolve_kind(spec):
    if spec is None:
        return "bm25"
    if not isinstance(spec, dict):
        raise ValueError("検索段の設定は辞書にしてください")
    kind = spec.get("kind", "bm25")
    if kind not in KINDS:
        raise ValueError("kind は bm25 か embed にしてください")
    return kind


# {"責務":{"search_stage_from_spec":"検索段の設定の kind（既定 bm25）を選んで search_stage を呼ぶ"},
#  "引数":{"spec":"kind（任意）・index_dir・k（既定 5）を持つ辞書","query":"検索語"},
#  "戻り値":"search_stage と同じ {results}",
#  "エラー":"resolve_kind・search_stage と同じ（ValueError）"}
def search_stage_from_spec(spec, query):
    kind = resolve_kind(spec)
    return search_stage(kind, spec.get("index_dir"), query, spec.get("k", 5))
