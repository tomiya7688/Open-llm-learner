# TAH の学習の引数（辞書）を確かめ、問題の一覧を日本語で返す純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: steps の上限は 1000000 とし、範囲の外は問題にする
# 判断: window は 1 以上の整数とし、上限は設けない（設計書に上限の指定が無いため）
# 判断: pattern は空でない文字列を求める（空の配置は parse_pattern で必ずエラーになるため）
# 判断: 項目の型や範囲の違いは例外にせず、problems に 1 件ずつ入れる

_STEPS_MIN = 1
_STEPS_MAX = 1000000
_WINDOW_MIN = 1
_REQUIRED = ("data_dir", "steps", "pattern", "window")


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_check_data_dir":"data_dir が空でない文字列か確かめ、問題があれば問題の文を返す"},
#  "引数":{"value":"data_dir の値"},
#  "戻り値":"問題の文（問題が無ければ None）",
#  "副作用":"なし"}
def _check_data_dir(value):
    if not isinstance(value, str):
        return "data_dir は文字列で指定してください。"
    if value.strip() == "":
        return "data_dir は空でない文字列で指定してください。"
    return None


# {"責務":{"_check_steps":"steps が 1 以上 1000000 以下の整数か確かめ、問題があれば問題の文を返す"},
#  "引数":{"value":"steps の値"},
#  "戻り値":"問題の文（問題が無ければ None）",
#  "副作用":"なし"}
def _check_steps(value):
    if not _is_int(value):
        return "steps は整数で指定してください。"
    if value < _STEPS_MIN or value > _STEPS_MAX:
        return "steps は 1 以上 1000000 以下で指定してください。"
    return None


# {"責務":{"_check_pattern":"pattern が空でない文字列か確かめ、問題があれば問題の文を返す"},
#  "引数":{"value":"pattern の値"},
#  "戻り値":"問題の文（問題が無ければ None）",
#  "副作用":"なし"}
def _check_pattern(value):
    if not isinstance(value, str):
        return "pattern は文字列で指定してください。"
    if value.strip() == "":
        return "pattern は空でない文字列で指定してください。"
    return None


# {"責務":{"_check_window":"window が 1 以上の整数か確かめ、問題があれば問題の文を返す"},
#  "引数":{"value":"window の値"},
#  "戻り値":"問題の文（問題が無ければ None）",
#  "副作用":"なし"}
def _check_window(value):
    if not _is_int(value):
        return "window は整数で指定してください。"
    if value < _WINDOW_MIN:
        return "window は 1 以上で指定してください。"
    return None


# {"責務":{"check_learn_args":"学習の引数を確かめ、問題の一覧を日本語で返す"},
#  "処理":["args が辞書か確かめる","必須のキーが無ければ問題に入れる","各項目を個別の確かめ関数で調べ、問題があれば問題に入れる","問題が空なら ok を True にする"],
#  "引数":{"args":"学習の引数の辞書。必須は data_dir（文字列）・steps（1〜1000000 の整数）・pattern（文字列）・window（1 以上の整数）"},
#  "戻り値":{"ok":"問題が無ければ True","problems":"問題の日本語の文の一覧（無ければ空の一覧）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"args が辞書でない時"},
#  "補足":["項目の型や範囲の違いは例外にせず problems に入れる","問題の並びは data_dir・steps・pattern・window の順にする"]}
def check_learn_args(args):
    if not isinstance(args, dict):
        raise TypeError("args は辞書で指定してください")

    problems = []

    # 必須のキーが無い時は、その旨を問題に入れる（値の確認はキーがある時だけ行う）
    for key in _REQUIRED:
        if key not in args:
            problems.append(key + " がありません。")

    checkers = (
        ("data_dir", _check_data_dir),
        ("steps", _check_steps),
        ("pattern", _check_pattern),
        ("window", _check_window),
    )
    for key, checker in checkers:
        if key in args:
            message = checker(args[key])
            if message is not None:
                problems.append(message)

    return {"ok": len(problems) == 0, "problems": problems}
