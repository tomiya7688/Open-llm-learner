# 判断: 純粋関数。副作用なし。
# 計算の精度（fp32・fp16・bf16）を表示名（FP32・FP16・BF16）に変える（U9409）。他の値は ValueError にする。
_LABELS = {"fp32": "FP32", "fp16": "FP16", "bf16": "BF16"}


# {"責務":"計算の精度を表示名に変える","処理":"precision が str かを確かめ、fp32・fp16・bf16 のいずれかなら対応する表示名を返す","引数":{"precision":"計算の精度。str で fp32・fp16・bf16 のいずれか"},"戻り値":"表示名（FP32・FP16・BF16 のいずれか）","エラー":{"TypeError":"precision が str でない","ValueError":"precision が fp32・fp16・bf16 のいずれでもない"}}
def neo_train_precision_label(precision: str) -> str:
    # 型を先に確かめる
    if not isinstance(precision, str):
        raise TypeError("precision は str で指定してください")
    # 対応しない値は表示名を作らずに拒否する
    if precision not in _LABELS:
        raise ValueError("precision は fp32・fp16・bf16 のいずれかで指定してください")
    return _LABELS[precision]
