# 判断: 純粋関数。副作用なし。
# 処理は辞書の引き当てだけで、既知の位置以外は ValueError とする。


# {"責務": "切り詰める位置を表示用の語にする", "処理": "left・right を「左から」「右から」に変換する", "引数": {"side": "切り詰める位置（str）。left・right のいずれか"}, "戻り値": "表示用の語（str）", "エラー": {"TypeError": "side が str でない", "ValueError": "side が left・right 以外"}}
def truncate_side_label(side: str) -> str:
    # 型を先に確認する（bool などの非 str は受け付けない）
    if not isinstance(side, str):
        raise TypeError("side は str で指定してください")
    # 位置と表示名の対応表（既知以外は ValueError）
    labels = {
        "left": "左から",
        "right": "右から",
    }
    if side not in labels:
        raise ValueError("side は left・right のいずれかである必要があります")
    return labels[side]
