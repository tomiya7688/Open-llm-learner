# 判断: 純粋関数。副作用なし。
# 精度の表は辞書で持ち、表に無い文字列は ValueError にする。


# 精度の記号から日本語の表示へ対応させる表
_PRECISION_LABELS = {
    "q8": "8 ビット量子化",
    "q4": "4 ビット量子化",
    "f16": "16 ビット浮動小数",
}


# {"責務": "書き出しの精度の記号を日本語の表示にする", "処理": "q8・q4・f16 を「8 ビット量子化」「4 ビット量子化」「16 ビット浮動小数」に対応させて返す", "引数": {"precision": "精度の記号。str で q8・q4・f16 のいずれか"}, "戻り値": "日本語の表示（str）", "エラー": {"TypeError": "precision が str でない", "ValueError": "q8・q4・f16 以外の文字列"}}
def neo_export_precision_label(precision: str) -> str:
    # 型を先に確認する
    if not isinstance(precision, str):
        raise TypeError("precision は str で指定してください")
    # 表に無い記号は受け付けない
    if precision not in _PRECISION_LABELS:
        raise ValueError("precision は q8・q4・f16 のいずれかである必要があります")
    return _PRECISION_LABELS[precision]
