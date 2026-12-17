# 学習に必要な量が、空きの容量に余裕率を掛けた上限に収まるかを判定する純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: need_bytes と have_bytes は int（bool は不可）で、0 以上を要求する
# 判断: margin は int または float（bool は不可）で、0 より大きく 1 以下を要求する（NaN も不可）
# 判断: limit_bytes は have_bytes に margin を掛けて int に切り捨てた値とする
# 判断: fits は need_bytes が limit_bytes 以下（ちょうど同じ値も収まる）の時に True とする

from __future__ import annotations


# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["fits の need_bytes と have_bytes の確認に使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、量としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"fits":"必要な量が、空きの容量と余裕率から決まる上限に収まるかを判定する"},
#  "処理":["need_bytes と have_bytes が 0 以上の int か確かめる","margin が 0 より大きく 1 以下の数か確かめる","have_bytes に margin を掛けて int に切り捨て、上限を求める","need_bytes が上限以下かで fits を決める"],
#  "引数":{"need_bytes":"学習に必要な量（バイト、0 以上）","have_bytes":"空いている容量（バイト、0 以上）","margin":"使ってよい割合（0 より大きく 1 以下、既定 0.85）"},
#  "戻り値":{"fits":"need_bytes が上限以下なら True","limit_bytes":"使ってよい上限（バイト、int）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"need_bytes か have_bytes が int でない時、margin が int か float でない時（bool は不可）","ValueError":"need_bytes か have_bytes が負の時、margin が 0 以下か 1 を超える時、margin が NaN の時"},
#  "補足":["空きが 0 バイトなら上限は 0 になり、need_bytes が 0 の時だけ収まる"]}
def fits(need_bytes: int, have_bytes: int, margin: float = 0.85) -> dict:
    # 量の型と範囲を確かめる
    _check_int("need_bytes", need_bytes, 0)
    _check_int("have_bytes", have_bytes, 0)

    # 余裕率の型と範囲を確かめる（NaN は比較が偽になるので、範囲の確認で弾かれる）
    if isinstance(margin, bool) or not isinstance(margin, (int, float)):
        raise TypeError("margin は int か float で指定してください")
    if not (0 < margin <= 1):
        raise ValueError("margin は 0 より大きく 1 以下で指定してください")

    # 空きの容量に余裕率を掛けて上限を求める（小数は切り捨て）
    limit_bytes = int(have_bytes * margin)

    # 必要な量が上限以下なら収まる
    return {"fits": need_bytes <= limit_bytes, "limit_bytes": limit_bytes}
