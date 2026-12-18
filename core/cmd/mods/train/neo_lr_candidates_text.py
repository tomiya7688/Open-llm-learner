# 判断: 候補は list に限り、要素は bool を除く数値で 0 より大きい有限な値だけを許す。最小と最大は float の値で比べ、指数表記は小数 2 桁の %e にする。


# {"責務": "学習率の候補一覧を日本語の一行にする", "処理": "候補の件数と最小・最大を求め、「候補 N 件（最小 a、最大 b）」の形にする。a と b は小数 2 桁の指数表記", "引数": {"values": "学習率の候補（list[float]）。空でなく、各要素は 0 より大きい有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "values が list でない、または要素が数値でない（bool を含む）", "ValueError": "values が空、または要素が 0 以下か有限でない"}}
import math


def neo_lr_candidates_text(values: list[float]) -> str:
    # 型を先に確認する（list に限り、要素は bool を数値として扱わない）
    if not isinstance(values, list):
        raise TypeError("values は list で指定してください")
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("values の要素は数値で指定してください")
    # 件数と値の範囲を確認する
    if len(values) == 0:
        raise ValueError("values は空でない必要があります")
    floats = [float(value) for value in values]
    for value in floats:
        if not math.isfinite(value) or value <= 0:
            raise ValueError("values の要素は 0 より大きい有限な値である必要があります")
    # 件数と最小・最大を指数表記で並べる
    return f"候補 {len(floats)} 件（最小 {min(floats):.2e}、最大 {max(floats):.2e}）"
