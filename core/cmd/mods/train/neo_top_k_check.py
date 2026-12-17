# 判断: bool・int 以外は TypeError。0〜1000 の外は ValueError にせず problems に入れる。0 は「無効（全候補を使う）」の note を付け、範囲外は判定不能の note を付ける。
from typing import Dict, List

TOP_K_MIN = 0
TOP_K_MAX = 1000


# {"責務": "top-k が0〜1000の範囲にあるかを検査し、使い方を一行で説明する", "処理": "bool と非 int を TypeError にし、範囲外を problems に記録し、0 は無効、1〜1000 は候補の絞り込みとして note を決める", "引数": {"top_k": "上位 k 件に候補を絞る値。int で、0〜1000 が有効範囲（0 は無効）"}, "戻り値": "ok（bool）、problems（str のリスト）、note（str）を持つ dict", "エラー": {"TypeError": "top_k が int でない、または bool"}}
def check_top_k(top_k: int) -> Dict[str, object]:
    # 型を先に確認する（bool は int の一種だが、候補数としては扱わない）
    if isinstance(top_k, bool) or not isinstance(top_k, int):
        raise TypeError("top_k は int で指定してください")
    problems: List[str] = _top_k_problems(top_k)
    return {"ok": not problems, "problems": problems, "note": _top_k_note(top_k)}


# {"責務": "top-k の範囲外の問題を文字列のリストにする", "処理": "下限未満と上限超過をそれぞれ判定し、該当する説明文を順に並べる", "引数": {"top_k": "検査する top-k（int）"}, "戻り値": "問題の説明文のリスト。範囲内なら空リスト", "エラー": {"TypeError": "なし（呼び出し元で型を確認済みの前提）", "ValueError": "なし"}}
def _top_k_problems(top_k: int) -> List[str]:
    found: List[str] = []
    # 負の値は候補数として意味がない
    if top_k < TOP_K_MIN:
        found.append(f"top-k {top_k} は {_range_text()} である必要があります")
    # 1000 を超える値は上限を超えている
    if top_k > TOP_K_MAX:
        found.append(f"top-k {top_k} は {_range_text()} である必要があります")
    return found


# {"責務": "top-k の有効範囲を表示用の文字列にする", "処理": "下限と上限の整数を「以上」「以下」の形でつなぐ", "引数": {}, "戻り値": "例: 0 以上 1000 以下 の形の文字列", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _range_text() -> str:
    # 範囲は整数で示す（小数点は付けない）
    return f"{TOP_K_MIN} 以上 {TOP_K_MAX} 以下"


# {"責務": "top-k の値に応じた使い方の説明を一行で返す", "処理": "0 は無効（全候補を使う）、範囲内の正の値は上位 k 件に絞る、範囲外は判定できない旨の文を返す", "引数": {"top_k": "説明する top-k（int）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "なし（呼び出し元で型を確認済みの前提）", "ValueError": "なし"}}
def _top_k_note(top_k: int) -> str:
    # 0 は絞り込みを行わないため、全候補を使うという意味になる
    if top_k == TOP_K_MIN:
        return "無効（全候補を使う）"
    # 範囲外の値は使い方を決められないので、その旨を返す
    if top_k < TOP_K_MIN or top_k > TOP_K_MAX:
        return f"範囲外（{TOP_K_MIN}〜{TOP_K_MAX}）のため使い方を決められません"
    return f"上位 {top_k} 件の候補に絞る"
