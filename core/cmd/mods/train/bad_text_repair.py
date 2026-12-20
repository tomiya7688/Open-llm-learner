# 文字化けの修復を行う（Q110）。文字列の行ごとに、制御文字と U+FFFD を取り除くか置き換える。
# 外部への通信・ファイルの読み書きは行わない。行数は変えず、入力のリストは書き換えない。
# {"責務":{"module":"文字化けした行の制御文字と置換文字を、選んだ方法で修復する"},
#  "処理":["_CONTROL_CHARS: 取り除く制御文字の集合を持つ","_MODES: 許される mode の一覧を持つ","repair_bad_text: 引数を検査し、各行を修復する"],
#  "補足":"タブ・改行・復帰は文章の構造に必要なので残す。U+FFFD は文字化けの印なので、remove では消し、replace では ? にする。"}

# 取り除く制御文字の集合。U+0000〜U+001F のうち、タブ(U+0009)・改行(U+000A)・復帰(U+000D)を除き、U+007F を加える。
_CONTROL_CHARS = frozenset(
    [chr(code) for code in range(0x00, 0x20) if code not in (0x09, 0x0A, 0x0D)]
    + [chr(0x7F)]
)

# 文字化けの置換文字（U+FFFD）。
_REPLACEMENT_CHAR = "\ufffd"

# 許される mode の一覧。
_MODES = ("remove", "replace")


# {"責務":{"repair_bad_text":"文字列のリストの各行から制御文字と U+FFFD を、mode に従って取り除くか置き換える"},
#  "処理":["lines が list であることを確かめる","各要素が str であることを確かめる","mode が remove か replace であることを確かめる","各行について制御文字を取り除く","replace なら U+FFFD を ? に置き換え、remove なら取り除く","修復後の行を新しいリストで返す"],
#  "引数":{"lines":"修復する文字列の行のリスト","mode":"remove（制御文字と U+FFFD を取り除く）か replace（U+FFFD を ? に置き換え、制御文字は取り除く）"},
#  "戻り値":{"repaired":"修復後の行のリスト。行数は入力と同じ"},
#  "副作用":{"なし":"入力の lines と各文字列は変更しない"},
#  "エラー":{"TypeError":"lines が list でない、または要素が str でない","ValueError":"mode が remove と replace のどちらでもない"},
#  "補足":["mode の検査は、型の検査の後に行う","同じ入力には同じ結果を返す"]}
def repair_bad_text(lines: list[str], mode: str) -> list[str]:
    # 引数 lines が list でなければ拒否する（tuple や str は受け付けない）
    if not isinstance(lines, list):
        raise TypeError("lines は list で指定してください")
    # 要素が str でない行があれば、推測せずに拒否する
    for index, line in enumerate(lines):
        if not isinstance(line, str):
            raise TypeError(f"lines[{index}] は str で指定してください")
    # mode が許される値でなければ拒否する（文字列以外の値も含む）
    if mode not in _MODES:
        raise ValueError("mode は remove か replace で指定してください")

    # 修復後の行を入れる新しいリスト（入力は変更しない）
    repaired = []
    for line in lines:
        # 制御文字を取り除く（replace でも共通の処理）
        cleaned = "".join(ch for ch in line if ch not in _CONTROL_CHARS)
        # mode に従って U+FFFD を置き換えるか取り除く
        if mode == "replace":
            cleaned = cleaned.replace(_REPLACEMENT_CHAR, "?")
        else:
            cleaned = cleaned.replace(_REPLACEMENT_CHAR, "")
        repaired.append(cleaned)
    # 行数は入力と同じ
    return repaired
