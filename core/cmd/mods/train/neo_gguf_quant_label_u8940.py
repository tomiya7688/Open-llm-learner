# 判断: 純粋関数。副作用なし。未知の種類は ValueError、型違いは TypeError とする。

# 量子化の種類と表示名の対応表
_QUANT_LABELS = {
    "q8_0": "8 ビット",
    "q4_0": "4 ビット",
    "f16": "16 ビット",
}


# {"責務": "GGUF の量子化の種類を日本語の表示名にする", "処理": "q8_0・q4_0・f16 を「8 ビット」「4 ビット」「16 ビット」に対応づけて返す", "引数": {"kind": "量子化の種類。q8_0・q4_0・f16 のいずれかの str"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "kind が str でない", "ValueError": "kind が q8_0・q4_0・f16 以外"}}
def gguf_quant_label(kind: str) -> str:
    # 型を先に確認する
    if not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 対応表にある種類だけ表示名を返す
    if kind not in _QUANT_LABELS:
        raise ValueError("kind は q8_0・q4_0・f16 のいずれかである必要があります")
    return _QUANT_LABELS[kind]
