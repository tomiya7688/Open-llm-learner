# 判断: 混同行列の種類は TP・FP・FN・TN の 4 つに限る。種類の大文字小文字は区別し、未知の種類は ValueError とする。件数の bool と小数は TypeError とする。
# {"責務": "混同行列のセルを「種類 件数」の一行にする", "処理": "kind が str で TP FP FN TN のいずれかか確認し、count（0 以上の int）と合わせて「TP 12」の形で返す", "引数": {"kind": "種類。str で TP FP FN TN のいずれか", "count": "件数。0 以上の int（bool は不可）"}, "戻り値": "表示用の一行 str", "エラー": {"TypeError": "kind が str でない、または count が int でない（bool を含む）", "ValueError": "kind が未知、または count が負"}}
_KINDS = ("TP", "FP", "FN", "TN")


def neo_confusion_cell_text(kind: str, count: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 種類と件数の範囲を確認する
    if kind not in _KINDS:
        raise ValueError("kind は TP FP FN TN のいずれかです")
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    return f"{kind} {count}"
