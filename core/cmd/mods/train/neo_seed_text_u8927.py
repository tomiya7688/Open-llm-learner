# 判断: 純粋関数。副作用なし。

# 許容するシードの最小値と最大値（32 ビット符号付き整数の非負側）
SEED_MIN = 0
SEED_MAX = 2147483647


# {"責務": "シード値を表示用の文字列にする", "処理": "seed が 0 以上 2147483647 以下の int なら「seed N」の形にして返す", "引数": {"seed": "シード値。0 以上 2147483647 以下の int（bool は不可）"}, "戻り値": "「seed N」の形の文字列", "エラー": {"TypeError": "seed が int でない（bool を含む）", "ValueError": "seed が 0 未満または 2147483647 を超える"}}
def neo_seed_text_u8927(seed: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int で指定してください")
    # 許容範囲を確認する
    if seed < SEED_MIN or seed > SEED_MAX:
        raise ValueError("seed は 0 以上 2147483647 以下である必要があります")
    return f"seed {seed}"
