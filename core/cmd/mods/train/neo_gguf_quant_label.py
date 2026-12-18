# 判断: 対応する量子化名は四種類に限り、表にない名前は推測せず ValueError にする。大文字小文字の違いも別の名前として扱う。


# 量子化名から短い説明への対応表
_QUANT_LABELS = {
    "Q4_K_M": "小型・軽量",
    "Q5_K_M": "バランス",
    "Q8_0": "高精度",
    "F16": "非量子化",
}


# {"責務": "GGUF の量子化名を利用者向けの短い説明にする", "処理": "str 型を確認し、対応表（Q4_K_M・Q5_K_M・Q8_0・F16）から説明を引く。表にない名前は ValueError にする", "引数": {"name": "量子化名（str）。Q4_K_M・Q5_K_M・Q8_0・F16 のいずれか"}, "戻り値": "説明の文字列（例: 小型・軽量）", "エラー": {"TypeError": "name が str でない", "ValueError": "対応表にない量子化名"}}
def gguf_quant_label(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 表にない名前は説明を作らず拒否する
    if name not in _QUANT_LABELS:
        raise ValueError("未対応の量子化名です: " + name)
    return _QUANT_LABELS[name]
