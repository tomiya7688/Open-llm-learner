#!/usr/bin/env python3
# $ と $$ の対応を数える純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: \ の次の 1 文字は読み飛ばす（\$ は区切りとして数えない）
# 判断: 区切りは「開き」と「閉じ」を交互に数え、開いたまま閉じない区切りは不一致とする
# 判断: 開きと違う種類（$ で始めて $$ で閉じるなど）で閉じた場合は不一致とし、その閉じは数える
# 判断: 空行で段落が変わった時に区切りが開いていれば、不一致とする
# 判断: 空文字列と空白だけの文字列は ValueError とする

# {"責務":{"_count_delimiters":"区切りの開きと閉じを数え、不一致があるかを調べる"},
#  "処理":["行を順に読み、\\ の次の 1 文字は読み飛ばす","$$ を優先して区切りとし、開いていなければ開き、開いていれば閉じとする","閉じの種類が開きと違えば不一致とし、空行で開いたままなら不一致とする"],
#  "引数":{"text":"検査する文字列"},
#  "戻り値":{"ok":"対応していれば true","open_count":"開きの数","close_count":"閉じの数"}}
def _count_delimiters(text):
    open_count = 0
    close_count = 0
    ok = True
    state = None  # 開いている区切り（None、"$"、"$$"）
    for line in text.split("\n"):
        line = line.rstrip("\r")
        # 空行で段落が変わるので、閉じていない区切りは不一致とする
        if line.strip() == "":
            if state is not None:
                ok = False
                state = None
            continue

        i = 0
        while i < len(line):
            ch = line[i]
            if ch == "\\":
                i += 2
                continue
            if ch == "$":
                delim = "$$" if line.startswith("$$", i) else "$"
                if state is None:
                    state = delim
                    open_count += 1
                else:
                    close_count += 1
                    if delim != state:
                        ok = False
                    state = None
                i += len(delim)
                continue
            i += 1

    if state is not None:
        ok = False
    return ok, open_count, close_count


# {"責務":{"latex_math_delimiter_check":"$ と $$ の区切りが対応しているかを数えて確かめる"},
#  "処理":["文字列か、空でないかを確かめる","_count_delimiters で開きと閉じを数え、不一致を調べる"],
#  "引数":{"text":"検査する文字列（LaTeX を含む Markdown など）"},
#  "戻り値":{"ok":"対応していれば true","open_count":"開きの数","close_count":"閉じの数"},
#  "エラー":{"TypeError":"text が文字列でない時","ValueError":"text が空の時"},
#  "補足":["開きと閉じの数が同じでも、種類の不一致があれば ok は false になる"]}
def latex_math_delimiter_check(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text.strip() == "":
        raise ValueError("text は空でない文字列で指定してください")

    ok, open_count, close_count = _count_delimiters(text)
    return {"ok": ok and open_count == close_count, "open_count": open_count, "close_count": close_count}
