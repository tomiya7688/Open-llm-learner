#!/usr/bin/env python3
# 写真の枚数を一冊の枚数で割り、冊ごとの枚数の一覧を作る純粋な計算。外部接続は行わない。
# {"責務":{"album_split":"写真の枚数と一冊の枚数から、冊ごとの枚数の一覧を作る"},
#  "処理":["入力の型と範囲を検査する","一冊の枚数で満たした冊を並べる","最後の冊に余りの枚数を入れる"],
#  "引数":[],"戻り値":[],"副作用":{}}


# {"責務":{"_check_int":"引数が整数であることを検査する"},"処理":["bool を除外して int か確かめる"],"引数":{"name":"エラー表示に使う引数名","value":"検査する値"},"戻り値":{"なし":"検査に通れば何も返さない"},"エラー":{"ValueError":"整数でない時"},"補足":["bool は int の一種だが、枚数として扱わないため拒否する"]}
def _check_int(name, value):
    # bool は int の部分型なので、真偽値を枚数として受け付けないよう先に除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")


# {"責務":{"split_into_albums":"写真の枚数を冊ごとの枚数に分け、一覧で返す"},"処理":["枚数と一冊の枚数を検査する","写真が 0 枚なら空の一覧を返す","一冊の枚数で割り、満たした冊を並べる","余りがあれば最後の冊に加える"],"引数":{"photo_count":"写真の枚数（0 以上の整数）","per_album":"一冊に入る枚数（1 以上の整数）"},"戻り値":{"counts":"冊ごとの枚数の一覧（順序は冊の順、合計は photo_count）"},"副作用":{},"エラー":{"ValueError":"整数でない、photo_count が負、または per_album が 1 未満の時"},"補足":["写真が 0 枚の時は冊を作らない"]}
def split_into_albums(photo_count, per_album):
    # 入力の型と範囲を先に確かめる
    _check_int("photo_count", photo_count)
    _check_int("per_album", per_album)
    if photo_count < 0:
        raise ValueError("photo_count は 0 以上で指定してください")
    if per_album < 1:
        raise ValueError("per_album は 1 以上で指定してください")
    # 写真が無ければ冊も作らない
    if photo_count == 0:
        return []
    # 満たした冊の数と、最後の冊に入る余りを求める
    full, remainder = divmod(photo_count, per_album)
    counts = [per_album] * full
    # 余りがあれば最後の冊に入れる
    if remainder > 0:
        counts.append(remainder)
    return counts
