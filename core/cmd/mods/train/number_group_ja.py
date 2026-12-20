#!/usr/bin/env python3
# 整数を 3 桁ごとにカンマで区切って表記するための純粋な計算。外部接続・ファイル入出力は行わない。
# {"責務":{"format_number_group_ja":"整数を3桁ごとにカンマで区切った文字列にする"},"処理":["bool と int 以外を型違いとして拒否する","負の数は絶対値で桁区切りし、先頭に - を付ける","0 は 0 として返す"],"引数":{"value":"表記する整数（int。bool と小数は不可）"},"戻り値":{"str":"桁区切りの文字列。負の数は先頭に - を付ける"},"エラー":{"TypeError":"値が int でない、または bool・小数などの型違いの時"},"補足":["例: 1234567 は 1,234,567 になる","bool は int の部分型だが、数値として扱わないため拒否する"]}
def format_number_group_ja(value):
    # bool は int の部分型なので、真偽値を数値として受け付けないよう先に除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("value は整数（int）で指定してください")
    # 符号を分けておき、桁区切りは絶対値に対して行う
    sign = "-" if value < 0 else ""
    digits = str(abs(value))
    # 下の桁から 3 桁ごとに区切りを入れる
    groups = []
    while len(digits) > 3:
        groups.insert(0, digits[-3:])
        digits = digits[:-3]
    groups.insert(0, digits)
    return sign + ",".join(groups)
