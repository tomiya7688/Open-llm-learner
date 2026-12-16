# 竹の長さの合計（U4805）。竹の一本ごとの長さの一覧から、合計の長さ（メートル）を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"竹の一本ごとの長さの一覧を合計し、小数第二位に丸める"},
#  "処理":["bamboo_total_length: 一覧の型と各要素の長さを確かめ、合計を誤差の少ない方法で求めて丸める"],
#  "補足":["判断（仮）: 空の一覧は 0.0 とする（設計書の指定どおり）。合計は math.fsum で求め、浮動小数点の誤差を減らす。"]}

import math


# {"責務":{"bamboo_total_length":"竹の一本ごとの長さの一覧から、合計の長さ（メートル）を小数第二位に丸めて求める"},
#  "処理":["一覧が list か tuple か確かめる","各要素が 0 以上の有限の数値か確かめる","要素の合計を math.fsum で求める","小数第二位に丸めて返す"],
#  "引数":{"lengths":"竹の一本ごとの長さ（メートル）の list または tuple"},
#  "戻り値":{"total":"合計の長さ（メートル）、小数第二位までの float"},
#  "エラー":"一覧が list / tuple でない時、要素が数値でない・有限でない・負の時は ValueError",
#  "補足":["空の一覧は 0.0 を返す"]}
def bamboo_total_length(lengths):
    # 一覧以外は、長さの並びとして推測せずに拒否する
    if not isinstance(lengths, (list, tuple)):
        raise ValueError("竹の長さは list か tuple で指定してください")
    # 一本ごとに、数値で、有限で、負でないことを確かめる
    for length in lengths:
        if isinstance(length, bool) or not isinstance(length, (int, float)):
            raise ValueError("竹の長さは数値で指定してください")
        if not math.isfinite(length):
            raise ValueError("竹の長さは有限の数値で指定してください")
        if length < 0:
            raise ValueError("竹の長さは 0 以上で指定してください")
    # 一覧の合計を求める（空の一覧なら 0.0 になる）
    total = math.fsum(lengths)
    # 小数第二位に丸めて返す
    return round(total, 2)
