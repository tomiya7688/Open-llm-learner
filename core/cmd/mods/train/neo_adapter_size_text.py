# 判断: MB は 1024 × 1024 バイトとする。四捨五入は .5 を切り上げ、組み込みの round（偶数丸め）は使わない。ランク・隠れ層サイズ・層数は int 1 以上のみ受け付け、bool は整数として扱わない。


import math


# {"責務": "アダプタの fp16 の目安サイズを「約 N.N MB」の一行にする", "処理": "2×ランク×隠れ層×層数×2×2 バイトを MB に換算し、小数 1 桁に四捨五入して文字列にする", "引数": {"rank": "ランク。int 1 以上", "hidden_size": "隠れ層サイズ。int 1 以上", "layers": "層数。int 1 以上"}, "戻り値": "表示用の一行文字列（例: 「約 12.5 MB」）", "エラー": {"TypeError": "いずれかが int でない（bool を含む）", "ValueError": "いずれかが 1 未満"}}
def neo_adapter_size_text(rank: int, hidden_size: int, layers: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    for name, value in (("rank", rank), ("hidden_size", hidden_size), ("layers", layers)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 値の範囲を確認する
    for name, value in (("rank", rank), ("hidden_size", hidden_size), ("layers", layers)):
        if value < 1:
            raise ValueError(f"{name} は 1 以上である必要があります")
    # fp16 は 1 要素 2 バイトで、A と B の 2 行列分を数える
    size_bytes = 2 * rank * hidden_size * layers * 2 * 2
    size_mb = size_bytes / (1024 * 1024)
    # 小数 1 桁へ .5 を切り上げる四捨五入をする
    tenths = math.floor(size_mb * 10 + 0.5)
    return f"約 {tenths // 10}.{tenths % 10} MB"
