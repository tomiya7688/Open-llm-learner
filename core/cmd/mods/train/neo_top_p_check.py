# 判断: float 以外（int を含む）と bool は TypeError。0.0 以下・1.0 超え・NaN・無限大は ValueError にせず problems に入れる。int の 1 も float で指定するよう求める。
import math
from typing import Dict, List

TOP_P_MIN_EXCLUSIVE = 0.0
TOP_P_MAX = 1.0


# {"責務": "top-p が0.0より大きく1.0以下かを検査する", "処理": "bool と float 以外を TypeError にし、有限性と範囲を確かめて問題を problems に記録する", "引数": {"top_p": "核サンプリングの確率しきい値。float で、0.0 より大きく 1.0 以下が有効範囲"}, "戻り値": "ok（bool）と problems（str のリスト）を持つ dict", "エラー": {"TypeError": "top_p が float でない（int を含む）、または bool"}}
def check_top_p(top_p: float) -> Dict[str, object]:
    # 型を先に確認する（int の 1 も含め、top-p は float で指定させる）
    if isinstance(top_p, bool) or not isinstance(top_p, float):
        raise TypeError("top_p は float で指定してください")
    problems: List[str] = _top_p_problems(top_p)
    return {"ok": not problems, "problems": problems}


# {"責務": "top-p の値が使えない理由を文字列のリストにする", "処理": "NaN・無限大を先に判定し、有限な値は0.0より大きいことと1.0以下であることを順に確かめる", "引数": {"top_p": "検査する top-p（float）"}, "戻り値": "問題の説明文のリスト。問題がなければ空リスト", "エラー": {"TypeError": "なし（呼び出し元で型を確認済みの前提）", "ValueError": "なし"}}
def _top_p_problems(top_p: float) -> List[str]:
    found: List[str] = []
    # 有限でない値は範囲の比較前に問題にする
    if not math.isfinite(top_p):
        found.append(f"top-p {top_p} は有限な値である必要があります")
        return found
    # 0.0 は含まない（0.0 は候補が残らないため無効）
    if top_p <= TOP_P_MIN_EXCLUSIVE:
        found.append(f"top-p {top_p} は {_bound_text()} である必要があります")
    # 1.0 は含む（1.0 は全候補を使う意味になる）
    if top_p > TOP_P_MAX:
        found.append(f"top-p {top_p} は {TOP_P_MAX:.1f} 以下である必要があります")
    return found


# {"責務": "top-p の下限（より大きい）を表示用の文字列にする", "処理": "下限の 0.0 を「0.0 より大きい」の形に整えて返す", "引数": {}, "戻り値": "例: 0.0 より大きい の形の文字列", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _bound_text() -> str:
    # 下限は含まないため「より大きい」で表す
    return f"{TOP_P_MIN_EXCLUSIVE:.1f} より大きい"
