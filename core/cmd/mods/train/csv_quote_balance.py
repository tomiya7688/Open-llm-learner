#!/usr/bin/env python3
# CSV の引用符が閉じているかを確かめ、閉じていない行番号を返す純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 引用符で始まれるのは、フィールドの先頭（行頭、またはカンマの直後）の引用符だけとする（途中の引用符は普通の文字）
# 判断: 引用符の中の「""」は引用符 1 つとして扱う
# 判断: 行番号は 1 始まりとし、閉じていない引用符を開いた行を返す
# 判断: 空文字列と空白だけの文字列は ValueError とする

# {"責務":{"csv_quote_balance":"CSV の引用符の開きと閉じを追い、閉じていない引用符を開いた行を返す"},
#  "処理":["文字列か、空でないかを確かめる","文字を順に読み、フィールドの先頭の引用符で引用を開始し、その行番号を記録する","引用の中では「\"\"」を読み飛ばし、単独の引用符で引用を閉じる","最後まで引用が閉じなければ、その開いた行を返す"],
#  "引数":{"text":"検査する CSV の文字列"},
#  "戻り値":{"ok":"引用符が全て閉じていれば true","open_line":"閉じていない引用符を開いた行番号（1 始まり、無ければ None）"},
#  "エラー":{"TypeError":"text が文字列でない時","ValueError":"text が空の時"},
#  "補足":["引用の中の改行は行番号を進めるが、フィールドの区切りとはみなさない"]}
def csv_quote_balance(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text.strip() == "":
        raise ValueError("text は空でない文字列で指定してください")

    in_quote = False
    quote_line = None  # 引用を開いた行番号（閉じていなければ残る）
    line_no = 1
    field_start = True  # 次の文字がフィールドの先頭か
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if in_quote:
            if ch == '"':
                # 「""」は引用符 1 つなので、両方読み飛ばす
                if i + 1 < n and text[i + 1] == '"':
                    i += 2
                    continue
                in_quote = False
                quote_line = None
                field_start = False
            elif ch == "\n":
                line_no += 1
            i += 1
            continue

        if ch == '"' and field_start:
            in_quote = True
            quote_line = line_no
            field_start = False
        elif ch == ",":
            field_start = True
        elif ch == "\n":
            line_no += 1
            field_start = True
        elif ch == "\r":
            pass
        else:
            field_start = False
        i += 1

    return {"ok": not in_quote, "open_line": quote_line}
