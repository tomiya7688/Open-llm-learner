#!/usr/bin/env python3
# 括弧（() [] {}）の対応を検査する純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 引用符は同じ行の中で閉じるものだけ文字列とみなし、閉じない引用符（don't など）は普通の文字として数える
# 判断: 文字列の中のエスケープ（バックスラッシュ）は次の 1 文字を読み飛ばす
# 判断: 位置は 0 始まりの文字位置とし、閉じ忘れは最初に開いたままの括弧の位置を返す

# {"責務":{"_find_string_end":"開始の引用符に対応する閉じ引用符の位置を、同じ行の中で探す"},
#  "引数":{"text":"検査する文字列","start":"開始の引用符の位置"},
#  "戻り値":"閉じ引用符の位置（無ければ None）"}
def _find_string_end(text, start):
    quote = text[start]
    n = len(text)
    j = start + 1
    while j < n and text[j] != "\n":
        # バックスラッシュは次の 1 文字をエスケープとして読み飛ばす
        if text[j] == "\\":
            j += 2
            continue
        if text[j] == quote:
            return j
        j += 1
    return None


# {"責務":{"_ng":"不一致の結果の辞書を作る"},
#  "引数":{"pos":"不一致の括弧の位置","ch":"不一致の括弧の文字","reason":"不一致の理由"},
#  "戻り値":{"判定":"不一致","位置":"0 始まりの文字位置","文字":"その括弧","理由":"不一致の理由"}}
def _ng(pos, ch, reason):
    return {"判定": "不一致", "位置": pos, "文字": ch, "理由": reason}


# {"責務":{"bracket_balance_check":"括弧の対応を検査し、最初の不一致の位置を返す"},
#  "処理":["文字列か確かめる","先頭から順に読み、引用符は同じ行で閉じるものだけ読み飛ばす","開き括弧はスタックに積み、閉じ括弧は直前の開き括弧と種類が合うか確かめる","合わない閉じ括弧、開き括弧のない閉じ括弧で不一致を返す","終わりにスタックが残れば、最初に開いたままの括弧の位置で不一致を返す"],
#  "引数":{"text":"検査する文字列"},
#  "戻り値":{"判定":"一致または不一致","位置":"最初の不一致の 0 始まり位置（一致なら None）","文字":"不一致の括弧（一致なら None）","理由":"判定の理由の文言"},
#  "エラー":"text が文字列でないときは ValueError",
#  "補足":["括弧が一つも無い文字列は一致とする","空の文字列は一致とする"]}
def bracket_balance_check(text):
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")

    # 開き括弧の位置と種類を積む（閉じ括弧と突き合わせる）
    stack = []
    pairs = {")": "(", "]": "[", "}": "{"}
    openers = "([{"
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]

        # 引用符の中の括弧は数えない（同じ行で閉じない引用符は普通の文字として扱う）
        if ch in "\"'":
            end = _find_string_end(text, i)
            if end is not None:
                i = end + 1
                continue
            i += 1
            continue

        if ch in openers:
            stack.append((i, ch))
        elif ch in pairs:
            # 対応する開き括弧が無い閉じ括弧は、その位置で不一致
            if not stack:
                return _ng(i, ch, "閉じ括弧に対応する開き括弧がない")
            _, top = stack.pop()
            if top != pairs[ch]:
                return _ng(i, ch, "開き括弧 " + top + " と対応しない")
        i += 1

    # 閉じられずに残った括弧は、最初に開いたものの位置で不一致
    if stack:
        pos, ch = stack[0]
        return _ng(pos, ch, "閉じ括弧がない")

    return {"判定": "一致", "位置": None, "文字": None, "理由": "括弧は対応している"}
