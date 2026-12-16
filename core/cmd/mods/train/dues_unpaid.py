#!/usr/bin/env python3
# 会員の名簿と納入済みの名前から、未納の会員だけを名前順に返す純粋な関数。外部接続はしない。


def _check_names(names, label):
    # {"責務":{"_check_names":"名前の一覧が空でない文字列の並びかを確かめる"},"処理":["一覧が list か tuple か確かめる","各名前が空でない文字列か確かめる"],"引数":{"names":"確かめる名前の一覧","label":"エラー文に使う一覧の名前"},"戻り値":{},"エラー":{"ValueError":"一覧でない・空でない文字列でない名前がある"},"副作用":{}}
    # 一覧は list か tuple でなければならない
    if not isinstance(names, (list, tuple)):
        raise ValueError("%sは一覧で指定してください: %r" % (label, names))
    for name in names:
        # 各名前は空でない文字列でなければならない
        if not isinstance(name, str) or not name:
            raise ValueError("%sの名前は空でない文字列で指定してください: %r" % (label, name))


def unpaid_dues(members, paid):
    # {"責務":{"unpaid_dues":"会員の名簿から納入済みの名前を除き、未納の会員を名前順に返す"},"処理":["名簿と納入済みの一覧を検証する","名簿に同じ名前が二度ないか確かめる","納入済みの名前を集合にする","名簿から納入済みでない名前を残す","名前の順（文字の順）に並べて返す"],"引数":{"members":"会員の名前の一覧（重複は不可）","paid":"納入済みの会員の名前の一覧"},"戻り値":{"unpaid":"未納の会員の名前の一覧（名前の順）"},"エラー":{"ValueError":"一覧でない・名前が空でない文字列でない・名簿に重複がある"},"副作用":{},"補足":["納入済みに無い名前は、名簿にあれば未納とする","入力の一覧は変更しない"]}
    # 名簿と納入済みの一覧を検証する
    _check_names(members, "会員の名簿")
    _check_names(paid, "納入済みの一覧")
    # 同じ会員が名簿に二度あると未納の判定が決まらないので例外にする
    if len(set(members)) != len(members):
        raise ValueError("会員の名簿に同じ名前が二度あります")
    # 納入済みの名前を集合にして照合を速くする
    paid_set = set(paid)
    # 納入済みでない会員だけを残す
    unpaid = [name for name in members if name not in paid_set]
    # 名前の順に並べて返す
    return sorted(unpaid)
