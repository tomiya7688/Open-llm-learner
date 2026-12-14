# 脚本の場面の割り（U2602）。場所や時刻を示す見出し行を目印にして、文字の規則だけで場面に分ける。
# 標準ライブラリだけで動く。


# 目印の一覧を検査し、前後の空白を除いた語の一覧を返す。
# {"責務":{"_check_markers":"目印の一覧が文字列の列で、空でない語だけかを確かめ、前後の空白を除く"},
#  "処理":["目印の一覧が list か tuple かを確かめる","各要素が str で、前後の空白を除いて空でないかを確かめる"],
#  "引数":{"markers":"目印の語の一覧（list か tuple の str）"},
#  "戻り値":{"cleaned":"前後の空白を除いた目印の語の一覧（list of str）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"一覧でない、要素が str でない、または空の語を含む時"}}
def _check_markers(markers):
    # 文字列そのものを渡されると、一文字ずつ列として扱われてしまうので拒む
    if not isinstance(markers, (list, tuple)):
        raise ValueError("markers は list か tuple にしてください")
    cleaned = []
    for marker in markers:
        if not isinstance(marker, str):
            raise ValueError("目印の語は str にしてください")
        stripped = marker.strip()
        # 空の語は全ての行に当たり、場面の区切りとして意味を持たない
        if stripped == "":
            raise ValueError("目印の語は空にできません")
        cleaned.append(stripped)
    return cleaned


# 文字列を、目印の行の前で区切った場面の列にする。目印の判定は行の先頭だけで行う。
# {"責務":{"split_scenes":"脚本の文字列を、見出し行の目印で区切った場面の列にする"},
#  "処理":["_check_markers で目印の一覧を検査する","文字列を行に分ける","行の先頭（前の空白を除く）が目印で始まる時、そこを新しい場面の始まりとする","目印より前の行は、最初の場面として扱う","各場面の末尾の改行を除き、空白だけの場面は捨てる"],
#  "引数":{"text":"脚本の文字列（str）","markers":"場面の始まりを示す見出し語の一覧（list か tuple の str）"},
#  "戻り値":{"scenes":"場面の文字列の列（list of str、出現順）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"text が str でない、または markers が不正な時"},
#  "補足":["目印の語が無い時は、空でなければ全体を一つの場面にする","文章の途中に目印の語があっても区切らない（行の先頭だけを見る）","各場面は見出し行から始まり、行の内容は改変しない"]}
def split_scenes(text, markers):
    # 本文が文字列でなければ、行に分けられない
    if not isinstance(text, str):
        raise ValueError("text は str にしてください")
    cleaned = _check_markers(markers)

    # 場面ごとの行の一時置き場。目印より前の行も最初の場面として集める
    scenes = []
    current_lines = []
    for line in text.split("\n"):
        # 行頭の空白を除いて、目印で始まるかを見る
        head = line.lstrip()
        if any(head.startswith(marker) for marker in cleaned):
            # 目印の行は新しい場面の始まりなので、ここまでの場面を確定する
            scenes.append(current_lines)
            current_lines = [line]
        else:
            current_lines.append(line)
    scenes.append(current_lines)

    result = []
    for lines in scenes:
        # 場面の末尾に残った改行を除く
        scene = "\n".join(lines).rstrip("\n")
        # 空白だけの場面は捨てる
        if scene.strip() == "":
            continue
        result.append(scene)
    return result
