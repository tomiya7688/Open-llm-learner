#!/usr/bin/env python3
# 印刷の用紙の枚数を数える純粋な関数。外部への通信はしない。
# {"責務":{"print_count":"部数・頁数・両面かどうかから用紙の枚数を求める"},
#  "処理":["入力の型と範囲を検査する","一部あたりの用紙の枚数を決める","部数を掛けて合計を返す"],
#  "引数":{"copies":"部数（一以上の整数）","pages":"一部の頁数（一以上の整数）","duplex":"両面なら真"},
#  "戻り値":{"sheets":"必要な用紙の枚数（整数）"},"副作用":{},"エラー":{"ValueError":"整数でない・一未満・真偽値でない"}}


def _check_positive_int(name, value):
    # 真偽値は整数の部分型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < 1:
        raise ValueError(f"{name} は一以上で指定してください")


def sheets_needed(copies, pages, duplex):
    # {"責務":{"sheets_needed":"部数・頁数・両面の指定から用紙の枚数を求める"},
    #  "処理":["部数と頁数を検査する","両面なら頁数を二で割って切り上げる","一部の枚数に部数を掛ける"],
    #  "引数":{"copies":"部数","pages":"一部の頁数","duplex":"両面なら真、片面なら偽"},
    #  "戻り値":{"sheets":"用紙の枚数"},"副作用":{},"エラー":{"ValueError":"部数・頁数が一以上の整数でない、または duplex が真偽値でない"}}
    _check_positive_int("copies", copies)
    _check_positive_int("pages", pages)
    if not isinstance(duplex, bool):
        raise ValueError("duplex は真偽値で指定してください")
    # 両面は一枚に二頁を載せるので、頁数を二で割って切り上げる
    per_copy = (pages + 1) // 2 if duplex else pages
    return per_copy * copies
