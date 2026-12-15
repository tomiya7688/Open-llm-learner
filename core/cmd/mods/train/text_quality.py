# 学習データの行ごとの品質の問題を見つける（U3008）。上限超過、制御文字、先頭末尾の空白、空の行の連続を見つける。
# {"責務":{"module":"学習の前に直すべき行を、行番号と問題の種類で示す"},
#  "処理":["入力と上限を検査する","各行について上限超過、制御文字、先頭末尾の空白、空の行の連続を調べる","問題を行番号の順に返す"],
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"上限が 1 未満の整数でない、または入力が文字列の列でない"}}
import unicodedata

# 制御文字の判定から除く文字（改行とタブは行の中に普通に現れるため）
KEEP_CONTROL = ("\n", "\r", "\t")
DEFAULT_MAX_LEN = 2000
PROBLEM_TOO_LONG = "too_long"
PROBLEM_CONTROL = "control_char"
PROBLEM_EDGE_SPACE = "edge_space"
PROBLEM_REPEATED_BLANK = "repeated_blank"


# {"責務":{"_validate_texts":"入力が文字列の列であることを確かめる"},
#  "引数":{"texts":"検査する入力"},"戻り値":[],"エラー":{"ValueError":"list か tuple でない、または要素が文字列でない"}}
def _validate_texts(texts):
    # 文字列そのものや bytes は行の列ではないので拒否する
    if not isinstance(texts, (list, tuple)):
        raise ValueError("texts は文字列の列（list か tuple）にしてください")
    for i, text in enumerate(texts):
        if not isinstance(text, str):
            raise ValueError("texts[" + str(i) + "] が文字列ではありません")


# {"責務":{"_check_max_len":"上限の文字数が 1 以上の整数であることを確かめる"},
#  "引数":{"max_len":"行の上限の文字数"},"戻り値":[],"エラー":{"ValueError":"整数でない、bool、または 1 未満"}}
def _check_max_len(max_len):
    # bool は整数の部類に入るので、上限の数としては拒否する
    if isinstance(max_len, bool) or not isinstance(max_len, int):
        raise ValueError("max_len は整数にしてください")
    if max_len < 1:
        raise ValueError("max_len は 1 以上にしてください")


# {"責務":{"_has_control":"行に改行とタブを除く制御文字が含まれるかを調べる"},
#  "引数":{"line":"調べる行"},"戻り値":{"found":"含まれれば True"},"エラー":[]}
def _has_control(line):
    # 制御文字は Unicode の区分 Cc で判定する（改行とタブは KEEP_CONTROL で除く）
    return any(
        unicodedata.category(ch) == "Cc" and ch not in KEEP_CONTROL
        for ch in line
    )


# 学習データの行の品質の問題を、行番号と種類の一覧で返す（U3008）。
# {"責務":{"check_quality":"行ごとに上限超過、制御文字、先頭末尾の空白、空の行の連続を見つける"},
#  "処理":["入力と上限を検査する","各行を順に見て、該当する問題を記録する","空の行が前の行に続いた時は repeated_blank とする"],
#  "引数":{"texts":"文字列の列（一つの要素を一行とする）","max_len":"行の上限の文字数（既定 2000）"},
#  "戻り値":[{"line":"行番号（1 から始まる）","problem":"too_long・control_char・edge_space・repeated_blank のどれか"}],
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"max_len が 1 未満の整数でない、または texts が文字列の列でない"},
#  "補足":["同じ行に複数の問題があれば、問題ごとに別の項目にする","項目は行番号の昇順で、同じ行では too_long、control_char、edge_space、repeated_blank の順","空の行は空白だけの行も含み、strip して空になる行とする"]}
def check_quality(texts, max_len=DEFAULT_MAX_LEN):
    _validate_texts(texts)
    _check_max_len(max_len)
    found = []
    # 直前の行が空だったかどうか（空の行の連続を見つけるために使う）
    prev_blank = False
    for idx, line in enumerate(texts):
        number = idx + 1
        blank = line.strip() == ""
        # 字数の上限を超える行
        if len(line) > max_len:
            found.append({"line": number, "problem": PROBLEM_TOO_LONG})
        # 改行とタブを除く制御文字を含む行
        if _has_control(line):
            found.append({"line": number, "problem": PROBLEM_CONTROL})
        # 先頭か末尾に空白がある行（空白を除くと長さが変わる）
        if line != line.lstrip() or line != line.rstrip():
            found.append({"line": number, "problem": PROBLEM_EDGE_SPACE})
        # 空の行が二つ以上続く時、二つ目以降を報告する
        if blank and prev_blank:
            found.append({"line": number, "problem": PROBLEM_REPEATED_BLANK})
        prev_blank = blank
    return found
