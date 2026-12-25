"""Issue #145 の学習データ品質操作を assist の操作表に登録する。

操作名と実行関数の対応を OPS にまとめる。各関数は params（dict）を受け取り、結果の dict を返す。
"""

from data_quality import contamination_ratio, dedupe, exact_duplicate_count


# {"責務":"params が dict であることを確かめる","処理":["isinstance で dict かを判定する"],"引数":{"params":"確かめる値"},"戻り値":"なし（不正なら例外）","エラー":"dict でない場合 TypeError"}
def _require_dict(params):
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")


# {"責務":"params に必須キーがあることを確かめる","処理":["必須キーを順に調べる","無いキーがあれば日本語のメッセージで報告する"],"引数":{"params":"確かめる dict","keys":"必須キーの tuple"},"戻り値":"なし（不正なら例外）","エラー":"必須キーが無い場合 ValueError"}
def _require_keys(params, keys):
    for key in keys:
        if key not in params:
            raise ValueError(f"必須キー '{key}' がありません")


# {"責務":"学習データと評価データの汚染率を求める操作を実行する","処理":["params が dict であることを確かめる","train と eval の存在を確かめる","n が省略されていれば 8 を使う","contamination_ratio で汚染率を求める"],"引数":{"params":"train（list[str]）、eval（list[str]）、n（int、省略可）を持つ dict"},"戻り値":"キー ratio を持つ dict（ratio は float）","エラー":"params が dict でない場合 TypeError、train か eval が無い場合 ValueError"}
def run_contamination(params):
    _require_dict(params)
    _require_keys(params, ("train", "eval"))
    n = params.get("n", 8)
    ratio = contamination_ratio(params["train"], params["eval"], n=n)
    return {"ratio": ratio}


# {"責務":"文字列 list の完全一致の重複を除く操作を実行する","処理":["params が dict であることを確かめる","texts の存在を確かめる","dedupe で重複を除く","exact_duplicate_count で重複件数を数える"],"引数":{"params":"texts（list[str]）を持つ dict"},"戻り値":"キー texts（除去後の list）と duplicates（重複件数）を持つ dict","エラー":"params が dict でない場合 TypeError、texts が無い場合 ValueError"}
def run_dedupe(params):
    _require_dict(params)
    _require_keys(params, ("texts",))
    texts = params["texts"]
    return {
        "texts": dedupe(texts),
        "duplicates": exact_duplicate_count(texts),
    }


# 操作名から実行関数への対応表。assist の呼び出し口はこの表だけを参照する
OPS = {
    "utility_contamination": run_contamination,
    "utility_dedupe": run_dedupe,
}
