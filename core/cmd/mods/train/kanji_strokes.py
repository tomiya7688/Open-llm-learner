#!/usr/bin/env python3
# 文字の列と画数の表から、画数の合計を返す純粋な関数。外部接続はしない。


def _check_table(stroke_table):
    # {"責務":{"_check_table":"画数の表が 1 文字の文字列から正の整数への対応かを確かめる"},"処理":["表が dict か確かめる","各キーが 1 文字の文字列か確かめる","各値が 1 以上の整数か確かめる"],"引数":{"stroke_table":"文字から画数への対応を表す dict"},"戻り値":{},"エラー":{"ValueError":"dict でない・キーが 1 文字でない・値が 1 以上の整数でない"},"副作用":{}}
    if not isinstance(stroke_table, dict):
        raise ValueError("画数の表は dict で指定してください: %r" % (stroke_table,))
    for char, strokes in stroke_table.items():
        # 表のキーは 1 文字の文字列でなければならない
        if not isinstance(char, str) or len(char) != 1:
            raise ValueError("画数の表の文字は 1 文字の文字列で指定してください: %r" % (char,))
        # 画数は 1 以上の整数（bool は数として扱わない）
        if isinstance(strokes, bool) or not isinstance(strokes, int) or strokes < 1:
            raise ValueError("画数は 1 以上の整数で指定してください（%s）: %r" % (char, strokes))


def total_strokes(text, stroke_table):
    # {"責務":{"total_strokes":"文字の列を一字ずつ画数の表で引き、画数の合計を返す"},"処理":["文字列と画数の表を検証する","文字を一字ずつ取り出す","表にない文字なら例外にする","表の画数を合計に足す"],"引数":{"text":"画数を数える文字の列","stroke_table":"文字から画数（1 以上の整数）への dict"},"戻り値":{"total":"画数の合計 int（空の文字列なら 0）"},"エラー":{"ValueError":"text が文字列でない・表が不正・表にない文字がある"},"副作用":{},"補足":["同じ文字が複数あれば、その回数だけ足す","入力は変更しない"]}
    if not isinstance(text, str):
        raise ValueError("文字の列は文字列で指定してください: %r" % (text,))
    _check_table(stroke_table)

    total = 0
    for char in text:
        # 表にない文字は画数を推測せず例外にする
        if char not in stroke_table:
            raise ValueError("画数の表にない文字があります: %r" % (char,))
        total += stroke_table[char]
    return total
