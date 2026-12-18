# 判断: 精度名は固定の対応表で日本語に変換する。表に無い名前は ValueError とし、推測で別の表示にしない。型違いは TypeError とする。
_PRECISION_LABELS = {
    "fp32": "32 ビット",
    "fp16": "16 ビット",
    "bf16": "16 ビット（bf16）",
    "int8": "8 ビット",
}


# {"責務": "学習精度の名前を日本語の表示名にする", "処理": "fp32・fp16・bf16・int8 を対応表で「32 ビット」「16 ビット」「16 ビット（bf16）」「8 ビット」に変換する", "引数": {"precision": "精度名の str。fp32・fp16・bf16・int8 のいずれか"}, "戻り値": "表示用の日本語文字列", "エラー": {"TypeError": "precision が str でない", "ValueError": "precision が対応表に無い"}}
def neo_precision_label_text(precision: str) -> str:
    # 型を先に確認する
    if not isinstance(precision, str):
        raise TypeError("precision は str で指定してください")
    # 対応表に無い精度は受け付けない
    if precision not in _PRECISION_LABELS:
        raise ValueError("precision は fp32・fp16・bf16・int8 のいずれかである必要があります")
    return _PRECISION_LABELS[precision]
