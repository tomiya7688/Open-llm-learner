# コピー用紙の束数を求める（U5413）。ページ数と部数を受け取り、必要な用紙の束の数（束）を返す。
# 判断: 1 束は 500 枚とし、表示は「N 束」とする。ページ数と部数は整数だけを受け付ける（小数の枚数は無いため）。
# 外部への通信・ファイルI/Oは行わない。
# {"責務":{"module":"ページ数と部数から必要な束数を切り上げで求め、表示文を作る"},
#  "処理":["_check_int: 整数で範囲内か検査する","paper_ream_count: 総枚数を 500 で割って切り上げる（整数の計算）","paper_ream_count_display: 束数に単位を付けた表示文を作る"],
#  "補足":"切り上げは「(枚数 + 499) ÷ 500」の整数の計算で行い、浮動小数を使わない。"}

# 1 束あたりの枚数
_SHEETS_PER_REAM = 500


# {"責務":{"_check_int":"値が整数で、指定の範囲に入っているか検査する"},
#  "処理":["真偽値と整数以外を拒否する","範囲の下限と上限を比べる","範囲外なら項目名と範囲を示して拒否する"],
#  "引数":{"value":"検査する値","low":"下限","high":"上限","name":"項目名"},
#  "戻り値":{"整数":"検査した整数"},
#  "エラー":"整数でない、範囲外の時は ValueError"}
def _check_int(value, low, high, name):
    # 真偽値は整数の一種だが、入力の取り違えなので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < low or value > high:
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"paper_ream_count":"ページ数と部数から必要な用紙の束数を切り上げで求める"},
#  "処理":["ページ数と部数を検査する","総枚数（ページ数 × 部数）を求める","500 で割って切り上げる"],
#  "引数":{"pages":"ページ数（1〜2000、整数）","copies":"部数（1〜500、整数）"},
#  "戻り値":{"束数":"必要な束数（整数、束）"},
#  "副作用":{},
#  "エラー":"整数でない、範囲外（ページ数 1〜2000、部数 1〜500）の時は ValueError"}
def paper_ream_count(pages, copies):
    pages = _check_int(pages, 1, 2000, "ページ数")
    copies = _check_int(copies, 1, 500, "部数")

    # 総枚数を 500 で割って切り上げる（余りが一つでもあれば一束増える）
    total = pages * copies
    return (total + _SHEETS_PER_REAM - 1) // _SHEETS_PER_REAM


# {"責務":{"paper_ream_count_display":"束数に単位を付けた日本語の表示文を作る"},
#  "処理":["束数を整数として扱う","「N 束」の形にする"],
#  "引数":{"reams":"束数（整数）"},
#  "戻り値":{"表示":"表示文（例: 「3 束」）"},
#  "エラー":"整数でない、負の時は ValueError"}
def paper_ream_count_display(reams):
    if isinstance(reams, bool) or not isinstance(reams, int) or reams < 0:
        raise ValueError("束数は 0 以上の整数で指定してください")
    return f"{reams} 束"
