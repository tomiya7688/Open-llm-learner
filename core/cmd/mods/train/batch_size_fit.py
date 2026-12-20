"""空きメモリから載せられるバッチ数を求める純粋関数を提供するモジュールです。"""


# {"責務": "空きメモリと一件あたりのバイト数から、載せられる最大のバッチ数を求める", "処理": "余裕を空きから引き、残りを一件あたりのバイト数で割った商を返す。空きが足りなければ 0 を返す", "引数": "free_bytes: 空きのバイト数（int、0 以上）。bytes_per_sample: 一件あたりのバイト数（int、1 以上）。reserve_bytes: 残しておく余裕のバイト数（int、0 以上、既定は 0）", "戻り値": "int。0 以上の載せられるバッチ数", "エラー": "型が int でない（bool を含む）場合は TypeError。負の free_bytes・reserve_bytes、または 1 未満の bytes_per_sample は ValueError", "補足": "入力は変更しない純粋関数。整数除算のため小数は切り捨てる"}
def fit_batch_size(free_bytes, bytes_per_sample, reserve_bytes=0):
    # 型の確認。bool は int の派生だが、数値として扱うと誤りやすいため除外する
    for name, value in (
        ("free_bytes", free_bytes),
        ("bytes_per_sample", bytes_per_sample),
        ("reserve_bytes", reserve_bytes),
    ):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int である必要があります: {type(value).__name__}")

    # 値の範囲の確認
    if free_bytes < 0:
        raise ValueError("free_bytes は 0 以上である必要があります")
    if bytes_per_sample < 1:
        raise ValueError("bytes_per_sample は 1 以上である必要があります")
    if reserve_bytes < 0:
        raise ValueError("reserve_bytes は 0 以上である必要があります")

    # 余裕を引いた残りを一件あたりのバイト数で割る。残りが無ければ 0 とする
    usable = free_bytes - reserve_bytes
    if usable <= 0:
        return 0
    return usable // bytes_per_sample
