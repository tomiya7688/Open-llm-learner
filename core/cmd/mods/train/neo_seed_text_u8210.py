# 判断: 同名の neo_seed_text.py が既存のため作り直さず、別名で作る。種は int（bool を除く）で 0 以上 2^32 - 1 以下だけを受け付ける。範囲外は ValueError、型違いは TypeError とする。


# {"責務": "乱数シードを『seed 数値』の表示文字列にする", "処理": "seed の型を確かめ、0 以上 2^32 - 1 以下か確かめてから『seed 』に数値を続けて返す", "引数": {"seed": "乱数シード（0 以上 4294967295 以下の int）"}, "戻り値": "例『seed 42』の形の表示文字列", "副作用": "なし", "エラー": {"TypeError": "seed が int でない（bool を含む）", "ValueError": "seed が 0 未満、または 2^32 - 1 を超える"}}
def seed_text(seed: int) -> str:
    # 型を先に確かめる（bool は int の一種だが種としては不正なので除く）
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int で指定してください")
    # 範囲（0 以上 2^32 - 1 以下）を確かめる
    if seed < 0 or seed > 2**32 - 1:
        raise ValueError("seed は 0 以上 2^32 - 1 以下で指定してください")
    return f"seed {seed}"
