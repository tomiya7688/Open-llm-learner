#!/usr/bin/env python3
# 回覧の既読確認の純粋な関数。外部への通信はしない。
# {"責務":{"circular_read":"名簿と既読の名前から、未読の名前だけを名簿の順に求める"},
#  "処理":["名簿の検査（空でない文字列・重複なし）","既読の名前が名簿にあるか検査する","名簿の順に既読でないものを集める"],
#  "引数":{"roster":"名簿（名前の一覧）","read":"既読の名前の一覧"},
#  "戻り値":{"unread":"未読の名前の一覧（名簿の順）"},"副作用":{},"エラー":{"ValueError":"名簿や既読の名前が不正"}}

def unread_members(roster, read):
    # {"責務":{"unread_members":"名簿の順に、未読の名前だけを返す"},"引数":{"roster":"名前の一覧","read":"既読の名前の一覧"},"戻り値":{"unread":"未読の名前の一覧"},"副作用":{},"エラー":{"ValueError":"名簿が不正、または既読が名簿にない"}}
    # 名簿の型と名前の検査
    if not isinstance(roster, list):
        raise ValueError("名簿は一覧である必要があります")
    seen = set()
    for name in roster:
        if not isinstance(name, str) or name == "":
            raise ValueError("名前は空でない文字列である必要があります")
        if name in seen:
            raise ValueError("名前が重複しています: " + name)
        seen.add(name)
    # 既読の一覧の型と、名簿にない名前の検査（入力の誤りを見逃さないため）
    if not isinstance(read, list):
        raise ValueError("既読は一覧である必要があります")
    for name in read:
        if name not in seen:
            raise ValueError("既読の名前が名簿にありません: " + str(name))
    # 既読の名前の集合を作り、名簿の順に未読だけを集める
    done = set(read)
    return [name for name in roster if name not in done]
