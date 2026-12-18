# 判断: 値は四捨五入せず小数 4 桁の書式で表す。表を壊す「|」と改行を含む名前は ValueError にする。
import math


# {"責務": "指標名と値から Markdown 表の 1 行を作る", "処理": "名前の型と内容を検査し、値を小数 4 桁にして「| 名前 | 値 |」の形に並べる", "引数": {"name": "指標名（空でない str。| と改行を含まない）", "value": "値（0 を含む有限な数）"}, "戻り値": "Markdown 表の 1 行の文字列", "エラー": {"TypeError": "name が str でない、または value が数値でない（bool を含む）", "ValueError": "name が空、| や改行を含む、または value が有限でない"}}
def neo_metric_row_text(name: str, value: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value は数値で指定してください")
    # 名前は空や表を壊す文字を含まないことを確認する
    if name.strip() == "":
        raise ValueError("name は空でない必要があります")
    if "|" in name or "\n" in name or "\r" in name:
        raise ValueError("name に | や改行は使えません")
    # 値が有限であることを確認する
    if not math.isfinite(value):
        raise ValueError("value は有限な値である必要があります")
    # 値は小数 4 桁にして表の 1 行にする
    return f"| {name} | {value:.4f} |"
