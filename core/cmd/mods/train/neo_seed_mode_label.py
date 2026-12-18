# 判断: 純粋関数。副作用なし。

# 生成の乱数の種類と日本語表示の対応表（固定の順に並べる）
_SEED_MODE_LABELS = {
    "fixed": "固定",
    "random": "毎回変える",
}


# {"責務": "生成の乱数の種類を日本語の表示名にする", "処理": "mode が fixed・random なら対応する表示名を返し、それ以外は ValueError にする", "引数": {"mode": "乱数の種類。fixed または random の str"}, "戻り値": "表示名の str（fixed は「固定」、random は「毎回変える」）", "エラー": {"TypeError": "mode が str でない", "ValueError": "mode が fixed・random のどちらでもない"}}
def neo_seed_mode_label(mode: str) -> str:
    # 型を先に確認する（str 以外は型の誤り）
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 対応表に無い値は範囲外として扱う
    if mode not in _SEED_MODE_LABELS:
        raise ValueError("mode は fixed・random のいずれかである必要があります")
    return _SEED_MODE_LABELS[mode]
