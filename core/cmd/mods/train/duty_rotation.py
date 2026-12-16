#!/usr/bin/env python3
# 当番の回し順を求める純粋な関数。外部への通信はしない。
# {"責務":{"duty_rotation":"名簿と開始の番号から、開始から一周する回し順を求める"},
#  "処理":["名簿の検査（空でない文字列・重複なし）","開始の番号（1 から名簿の人数まで）を検査する","開始の位置から名簿を一周する順を作る"],
#  "引数":{"roster":"名簿（名前の一覧）","start":"開始の番号（1 始まり）"},
#  "戻り値":{"order":"開始から一周する名前の一覧"},"副作用":{},"エラー":{"ValueError":"名簿や開始の番号が不正"}}

def rotation_order(roster, start):
    # {"責務":{"rotation_order":"開始の番号から名簿を一周する回し順を返す"},"引数":{"roster":"名前の一覧","start":"1 始まりの開始番号"},"戻り値":{"order":"回し順"},"副作用":{},"エラー":{"ValueError":"名簿が空・重複あり、または開始番号が範囲外"}}
    # 名簿の型と空でないことの検査
    if not isinstance(roster, list) or len(roster) == 0:
        raise ValueError("名簿は空でない一覧である必要があります")
    # 名前の検査（空でない文字列・重複なし）
    seen = set()
    for name in roster:
        if not isinstance(name, str) or name == "":
            raise ValueError("名前は空でない文字列である必要があります")
        if name in seen:
            raise ValueError("名前が重複しています: " + name)
        seen.add(name)
    # 開始番号の検査（bool は除く、1 から人数まで）
    if isinstance(start, bool) or not isinstance(start, int):
        raise ValueError("開始の番号は整数である必要があります")
    if start < 1 or start > len(roster):
        raise ValueError("開始の番号は 1 から名簿の人数までである必要があります")
    # 開始の位置（0 始まり）から名簿の末尾までと、先頭から開始の手前までをつなぐ
    head = start - 1
    return roster[head:] + roster[:head]
