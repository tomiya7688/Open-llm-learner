# 判断: 純粋関数。副作用なし。

# 対象の型の一覧（これ以外は範囲外）
_DTYPES = ("fp32", "fp16", "bf16")


# {"責務": "実行先が CPU のときに型が fp16 でないかを検査する", "処理": "dtype の範囲を確かめ、device が cpu かつ dtype が fp16 なら problems に「CPU では fp16 を避ける」を入れる。それ以外は ok", "引数": {"dtype": "型の名前。fp32・fp16・bf16 のいずれか", "device": "実行先の文字列。cpu のときだけ検査する"}, "戻り値": "{\"ok\": bool, \"problems\": [str] } の辞書", "エラー": {"TypeError": "dtype または device が str でない", "ValueError": "dtype が fp32・fp16・bf16 のいずれでもない"}}
def dtype_fallback_check(dtype: str, device: str) -> dict:
    # 型を先に確認する
    if not isinstance(dtype, str):
        raise TypeError("dtype は str で指定してください")
    if not isinstance(device, str):
        raise TypeError("device は str で指定してください")
    # 型の名前の範囲を確認する
    if dtype not in _DTYPES:
        raise ValueError("dtype は fp32・fp16・bf16 のいずれかである必要があります")
    # CPU で fp16 を使う組み合わせだけを問題とする
    problems = []
    if device == "cpu" and dtype == "fp16":
        problems.append("CPU では fp16 を避ける")
    return {"ok": not problems, "problems": problems}
