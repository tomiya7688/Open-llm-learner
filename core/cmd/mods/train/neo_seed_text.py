# 乱数の種を『seed=12345』の一行の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: seed は int（bool を除く）で 0 以上 2^32 未満だけを受け付ける。範囲外は ValueError、型違いと bool は TypeError にする。

from __future__ import annotations


# 種として受け付ける上限（2^32 は含まない）
SEED_LIMIT = 2**32


# {"責務":{"seed_line":"乱数の種を『seed=数値』の一行の文字列にする"},"処理":["seed が int（bool を除く）か確かめ、違えば TypeError にする","seed が 0 以上 2^32 未満か確かめ、違えば ValueError にする","『seed=』に続けて数値を並べた文字列を返す"],"引数":{"seed":"乱数の種（0 以上 2^32 未満の int）"},"戻り値":{"line":"例『seed=12345』の形の一行の文字列"},"副作用":"なし","エラー":{"TypeError":"seed が int でない時（bool を含む）","ValueError":"seed が 0 未満、または 2^32 以上の時"},"補足":["2^32 は 4294967296 である"]}
def seed_line(seed: int) -> str:
    # 型を確かめる（bool は int の一種だが、種としては不正なので除く）
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は整数で指定してください")

    # 範囲（0 以上 2^32 未満）を確かめる
    if seed < 0 or seed >= SEED_LIMIT:
        raise ValueError("seed は 0 以上 2^32 未満で指定してください")

    # 一行の表記にして返す
    return "seed=" + str(seed)
