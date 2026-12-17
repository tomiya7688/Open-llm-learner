# 判断: 精度名は既知の三種類に限り、表示名は表で一対一に定める。未知の精度名は推測せず ValueError にする。
# {"責務": "精度名を利用者向けの表示名にする", "処理": "fp32・fp16・bf16 を対応表で「32 ビット浮動小数」「16 ビット浮動小数」「bf16」に変換する", "引数": {"name": "精度名。\"fp32\" \"fp16\" \"bf16\" のいずれか"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "name が str でない（bool を含む）", "ValueError": "name が既知の精度名でない"}}
_PRECISION_LABELS = {
    "fp32": "32 ビット浮動小数",
    "fp16": "16 ビット浮動小数",
    "bf16": "bf16",
}


def neo_precision_label(name: str) -> str:
    # 型を先に確認する（bool は文字列として扱わない）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 対応表にない精度名は例外にする
    if name not in _PRECISION_LABELS:
        raise ValueError("未知の精度名です")
    return _PRECISION_LABELS[name]
