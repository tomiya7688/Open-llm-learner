#!/usr/bin/env python3
# 名前の一覧を、班の人数の差が一以下になるように乱数の種で決まる順番にして班分けする純粋な関数。
import math
import random


def split_groups(names, size, seed):
    # {"責務":{"split_groups":"名前の一覧を、乱数の種に従って並べ替え、班の人数の差が一以下の班に分ける"},"処理":["名前と班の人数と種を検証する","班の数を人数から求める","種で決まる乱数で名前を並べ替える","班数に合わせて人数を均等に割り、前の班から一人多く入れる"],"引数":{"names":"名前（空でない文字列）の一覧。重複不可","size":"一班の目安の人数（1 以上の整数）","seed":"乱数の種（整数）"},"戻り値":{"groups":"班ごとの名前のリストを並べたもの。班の人数は size 以下で、差は一以下"},"エラー":{"ValueError":"名前・人数・種の形式が不正、名前の重複"},"副作用":{},"補足":["同じ入力と同じ種なら同じ結果になる","入力の名前の一覧は変更しない","名前が空の一覧なら班は作らず空の一覧を返す"]}
    # 名前の一覧を検証する（文字列の一覧で、空や重複を拒否する）
    if not isinstance(names, (list, tuple)):
        raise ValueError("名前は一覧で指定してください")
    for name in names:
        if not isinstance(name, str) or not name:
            raise ValueError("名前は空でない文字列で指定してください: %r" % (name,))
    if len(set(names)) != len(names):
        raise ValueError("名前が重複しています")
    # 班の人数と種を検証する
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise ValueError("班の人数は 1 以上の整数で指定してください: %r" % (size,))
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("乱数の種は整数で指定してください: %r" % (seed,))

    # 名前が無ければ班は作らない
    if not names:
        return []

    # 班の数は、一班 size 人以下に収まる最小の数にする
    group_count = math.ceil(len(names) / size)
    # 乱数の種で並べ替える（入力の一覧は変更しない）
    shuffled = list(names)
    random.Random(seed).shuffle(shuffled)

    # 人数を班に均等に割る。余りは前の班から一人ずつ多く入れる
    base, extra = divmod(len(shuffled), group_count)
    groups = []
    start = 0
    for index in range(group_count):
        # この班の人数（前の extra 班だけ一人多い）
        count = base + 1 if index < extra else base
        groups.append(shuffled[start:start + count])
        start += count
    return groups
