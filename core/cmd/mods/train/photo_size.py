#!/usr/bin/env python3
# 写真の保存容量を見積もる純粋な関数。外部への通信はしない。
# {"責務":{"photo_size":"枚数と一枚あたりの大きさから必要な容量を MB と GB で求める"},
#  "処理":["枚数と大きさを検査する","枚数に一枚の大きさを掛けて MB を求める","MB を 1024 で割って GB を求める"],
#  "引数":{"count":"枚数（〇以上の整数）","mb_each":"一枚あたりの大きさ（MB、正の数）"},
#  "戻り値":{"storage_estimate":"{\"MB\": 合計MB, \"GB\": 合計GB} の辞書"},"副作用":{},
#  "エラー":{"ValueError":"枚数が整数でない・負、大きさが正の数でない、または型が違う"}}

_MB_PER_GB = 1024


def storage_estimate(count, mb_each):
    # {"責務":{"storage_estimate":"枚数と一枚の大きさから必要な容量を求める"},
    #  "処理":["枚数の型と範囲を検査する","大きさの型と正の値を検査する","枚数と大きさを掛けて MB を求める","MB を 1024 で割って GB を求める"],
    #  "引数":{"count":"枚数","mb_each":"一枚あたりの MB"},
    #  "戻り値":{"storage_estimate":"MB と GB の辞書"},"副作用":{},
    #  "エラー":{"ValueError":"入力が不正"}}
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError("count は〇以上の整数で指定してください")
    # 真偽値は数として扱わない
    if isinstance(mb_each, bool) or not isinstance(mb_each, (int, float)):
        raise ValueError("mb_each は数で指定してください")
    if mb_each <= 0:
        raise ValueError("mb_each は正の数で指定してください")
    total_mb = count * mb_each
    # 換算は割り算のまま行い、丸めない
    total_gb = total_mb / _MB_PER_GB
    return {"MB": total_mb, "GB": total_gb}
