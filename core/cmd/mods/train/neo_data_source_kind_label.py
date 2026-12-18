# 判断: 純粋関数。副作用なし。
"""データの出どころ（種別）を表示名に変える。"""

# 種別と表示名の対応（manual・import・generated・shared のみ）
_LABELS = {
    "manual": "手入力",
    "import": "取り込み",
    "generated": "生成",
    "shared": "共有",
}


# {"責務":"データの出どころの種別を表示名にする","処理":"種別が str か確かめ、対応する表示名を返す","引数":"kind: str 種別（manual・import・generated・shared のいずれか）","戻り値":"str 表示名（手入力・取り込み・生成・共有のいずれか）","エラー":"str 以外は TypeError、範囲外の文字列は ValueError"}
def neo_data_source_kind_label(kind):
    if not isinstance(kind, str):
        raise TypeError("種別は str で指定してください")
    if kind not in _LABELS:
        raise ValueError("未知の出どころ種別です")
    return _LABELS[kind]
