"""文字単位の差分を求める純粋な関数を提供するモジュール。

標準ライブラリの difflib だけを使い、副作用はない。
"""

from difflib import SequenceMatcher

# {
#   "責務": {"proofread_diff": "原文と修正文の文字単位の差分を、編集操作の列として返す"},
#   "処理": [
#     "両引数が str であることを確認し、違えば ValueError を送出する",
#     "原文と修正文が同一なら空の列を返す",
#     "SequenceMatcher で文字単位の対応を求め、equal 以外の区間だけを集める",
#     "各区間を op・old・new・start の辞書にして、原文上の位置順に返す"
#   ],
#   "引数": {
#     "original": "修正前の文字列（str）",
#     "revised": "修正後の文字列（str）"
#   },
#   "戻り値": {
#     "差分の列": "各要素は {\"op\": insert|delete|replace, \"old\": 原文側の文字列, \"new\": 修正文側の文字列, \"start\": 原文上の0始まりの位置}。equal の区間は含まない。同一なら []"
#   },
#   "副作用": "なし。引数を変更せず、外部の状態にも触れない",
#   "エラー": {
#     "ValueError": "original または revised が str でない場合"
#   },
#   "補足": "autojunk=False を指定し、長い文字列でも人手の校正に近い細かい差分を返す。"
# }
def proofread_diff(original: str, revised: str) -> list[dict]:
    # 引数の型を先に確認し、不正な入力は早い段階で弾く
    if not isinstance(original, str) or not isinstance(revised, str):
        raise ValueError("original と revised は str である必要があります")

    # 同一の文字列には差分がないので、空の列を返す
    if original == revised:
        return []

    # 文字単位で対応を求める（autojunk を切ると長文でも全文照合される）
    matcher = SequenceMatcher(None, original, revised, autojunk=False)

    result: list[dict] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        # 一致区間は差分ではないので飛ばす
        if tag == "equal":
            continue
        # 原文上の開始位置と、両側の文字列を差分の1要素にまとめる
        result.append(
            {
                "op": tag,
                "old": original[i1:i2],
                "new": revised[j1:j2],
                "start": i1,
            }
        )
    return result
