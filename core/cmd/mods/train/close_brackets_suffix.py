#!/usr/bin/env python3
# 途中まで書かれた文字列に、足りない閉じ括弧を付ける文字列を求める純粋な関数。外部接続・ファイル入出力は行わない。
# 判断: 括弧は { } [ ] ( ) の三種類、文字列は二重引用符で囲まれた部分とし、その中の括弧は数えない。
# 判断: 文字列が閉じていない時は、閉じ引用符を括弧より先に付ける。
# {"責務":{"module":"生成途中の文字列から、足りない閉じ括弧の文字列を求める"},"補足":["判定名は complete・open・mismatch の三つ"]}

# 開き括弧と、対応する閉じ括弧の組
_PAIRS = {"{": "}", "[": "]", "(": ")"}
# 閉じ括弧の集合（文字が閉じ括弧かを判定するために使う）
_CLOSERS = {"}", "]", ")"}


# {"責務":{"close_brackets_suffix":"途中まで書かれた文字列の、足りない閉じ括弧を求める"},"処理":["文字列でない時は ValueError にする","二重引用符の中を読み飛ばし、エスケープされた引用符も扱う","開き括弧を積み、閉じ括弧は積みの先頭と一致するか確かめる","不一致の閉じ括弧が来た時は mismatch として位置を返す","残った積みを逆順に閉じ、閉じていない文字列があれば先に引用符を付ける"],"引数":{"text":"途中まで書かれた文字列"},"戻り値":{"判定":"complete（足りない記号なし）・open（足りない記号あり）・mismatch（補えない）のいずれか","足りない閉じ括弧":"付け足す文字列（mismatch の時は空）","不一致の位置":"mismatch の時の文字位置、それ以外は None","文言":"判定の説明（日本語）"},"副作用":{},"エラー":{"ValueError":"text が文字列でない時"},"補足":["空の文字列は complete で、付け足す文字列は空になる"]}
def close_brackets_suffix(text):
    # 入力が文字列かを先に確かめる
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")
    # 開いている括弧の閉じ方を、後入れ先出しの積みで管理する
    expected = []
    in_string = False
    escaped = False
    for index, ch in enumerate(text):
        # 文字列の中では、括弧を数えずに引用符の終わりだけを探す
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        # 引用符に入ったら、文字列の中として読み飛ばす
        if ch == '"':
            in_string = True
            continue
        # 開き括弧なら、対応する閉じ括弧を積む
        if ch in _PAIRS:
            expected.append(_PAIRS[ch])
        # 閉じ括弧は、積みの先頭と一致しなければ補えないので不一致とする
        elif ch in _CLOSERS:
            if not expected or expected[-1] != ch:
                return {
                    "判定": "mismatch",
                    "足りない閉じ括弧": "",
                    "不一致の位置": index,
                    "文言": "閉じ括弧の対応が壊れています",
                }
            expected.pop()
    # 文字列が閉じていなければ、先に閉じ引用符を付ける
    suffix = ('"' if in_string else "") + "".join(reversed(expected))
    if suffix:
        return {
            "判定": "open",
            "足りない閉じ括弧": suffix,
            "不一致の位置": None,
            "文言": "足りない閉じ記号があります",
        }
    return {
        "判定": "complete",
        "足りない閉じ括弧": "",
        "不一致の位置": None,
        "文言": "閉じ記号は足りています",
    }
