# 合成処理（規則→検索→ranker→テンプレート）を一つの spec で順に実行する。
# {"責務":{"module":"stages の並びを順に実行し、各段の出力を次の段へ渡して最後の結果を返す"},
#  "処理":["spec と query を検める","段の順序を実行前に検める","規則・検索・順位付け・テンプレートの段を順に実行する"],
#  "補足":"成果物の保存と読込み（U655）は未実装。pipeline.py（op の連鎖実行）とは別の役割。"}
import bm25
import ranker
import rule_recipe

KINDS = ("rule", "bm25", "ranker", "template")
MAX_STAGES = 16
MAX_QUERY_CHARS = 1000


# {"責務":{"_check_spec":"spec と query を検め、段の順序（ranker は候補を作る bm25 の後）を確かめる"},
#  "引数":{"spec":"stages を持つ辞書","query":"問い"},
#  "戻り値":"段の一覧",
#  "エラー":"stages が空・多すぎる・未知の kind・順序が不正・query が空なら ValueError"}
def _check_spec(spec, query):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query を入れてください")
    if len(query) > MAX_QUERY_CHARS:
        raise ValueError("query は 1000 文字以内にしてください")
    stages = spec.get("stages") if isinstance(spec, dict) else None
    if not isinstance(stages, list) or not stages:
        raise ValueError("stages は 1 件以上の配列にしてください")
    if len(stages) > MAX_STAGES:
        raise ValueError("stages は 16 件以内にしてください")
    have_candidates = False
    for i, st in enumerate(stages):
        if not isinstance(st, dict) or st.get("kind") not in KINDS:
            raise ValueError("stages[%d] の kind は rule・bm25・ranker・template のいずれかにしてください" % i)
        kind = st["kind"]
        if kind == "bm25":
            have_candidates = True
        elif kind == "ranker" and not have_candidates:
            raise ValueError("stages[%d] の ranker の前に候補を作る bm25 段が必要です" % i)
        elif kind == "template" and not isinstance(st.get("template"), str):
            raise ValueError("stages[%d] の template は文字列にしてください" % i)
    return stages


# {"責務":{"run_composite":"段を順に実行する。規則が一致して reply があれば、そこで止めて返す"},
#  "処理":["spec を検める","rule は model_dir の規則で query を照合し、一致かつ reply があれば停止","bm25 は候補を作り、ranker は候補を並べ替える","template は {query}・{top}・{count} を置換して text にする"],
#  "引数":{"spec":"stages（kind と各段の設定）を持つ辞書","query":"問い"},
#  "戻り値":{"text":"最後の文字列（無ければ先頭候補）","candidates":"候補の文字列の配列","stopped_at":"規則で止めた段の番号（止めなければ null）"},
#  "エラー":"spec・query の誤り、各段の成果物の誤りは ValueError"}
def run_composite(spec, query):
    stages = _check_spec(spec, query)
    candidates = []
    text = None
    for i, st in enumerate(stages):
        kind = st["kind"]
        if kind == "rule":
            out = rule_recipe.rule_run({"model_dir": st.get("model_dir", ""), "input": query})
            if out.get("matched") and isinstance(st.get("reply"), str):
                # 規則が一致したので、後の段は実行せず返す
                return {"text": st["reply"], "candidates": candidates, "stopped_at": i}
        elif kind == "bm25":
            res = bm25.bm25_search({"model_dir": st.get("index_dir", ""), "query": query,
                                    "top_k": st.get("k", 5)})["results"]
            candidates = [r["text"] for r in res]
        elif kind == "ranker":
            if candidates:
                out = ranker.ranker_rank({"model_dir": st.get("model_dir", ""), "query": query,
                                          "candidates": candidates})
                candidates = [r["text"] for r in out["ranked"]]
        else:
            text = (st["template"].replace("{query}", query)
                    .replace("{top}", candidates[0] if candidates else "")
                    .replace("{count}", str(len(candidates))))
    if text is None and candidates:
        text = candidates[0]
    return {"text": text, "candidates": candidates, "stopped_at": None}


# {"責務":{"composite_run":"op 入口。req の spec と query で run_composite を呼ぶ"},
#  "引数":{"req":"spec と query を持つ辞書"},
#  "戻り値":"run_composite の結果",
#  "エラー":"run_composite と同じ（ValueError）"}
def composite_run(req):
    return run_composite(req.get("spec"), req.get("query"))
