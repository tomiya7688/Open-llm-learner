# 画像生成の指示文（プロンプト）を、主題・画風・寸法から整形する純粋な関数。
# 文字列の整形だけを行い、画面・学習本体・ファイル・通信には関わらない。標準ライブラリだけを使う。


# {"責務":{"_check_subject":"主題が空でない文字列かを検査し、前後の空白を除いて返す"},
#  "処理":["文字列かを確かめる","前後の空白を除く","空なら ValueError にする"],
#  "引数":{"subject":"画像の主題"},
#  "戻り値":"前後の空白を除いた主題の文字列",
#  "副作用":"なし",
#  "エラー":{"ValueError":"文字列でない・空白だけの場合"}}
def _check_subject(subject):
    # 文字列でない値は主題として扱わない
    if not isinstance(subject, str):
        raise ValueError("subject は文字列で指定してください")
    # 前後の空白を除き、空になったものは主題として使えない
    text = subject.strip()
    if text == "":
        raise ValueError("subject は空にできません")
    return text


# {"責務":{"_check_style":"画風が省略か、空でない文字列かを検査し、整形した文字列を返す"},
#  "処理":["None なら省略として None を返す","文字列かを確かめる","前後の空白を除き、空なら ValueError にする"],
#  "引数":{"style":"画風（省略可。None は省略）"},
#  "戻り値":"整形した画風の文字列、または省略の場合は None",
#  "副作用":"なし",
#  "エラー":{"ValueError":"文字列でない・空白だけの場合"}}
def _check_style(style):
    # 省略された画風は後で行を出さないため None のまま返す
    if style is None:
        return None
    if not isinstance(style, str):
        raise ValueError("style は文字列で指定してください")
    text = style.strip()
    if text == "":
        raise ValueError("style は空にできません")
    return text


# {"責務":{"_check_size":"寸法が省略か、幅と高さの int（1 以上・bool を除く）の組かを検査する"},
#  "処理":["None なら省略として None を返す","tuple か list で長さ 2 かを確かめる","各要素が bool でない int で 1 以上かを確かめる"],
#  "引数":{"size":"(幅, 高さ) の組（省略可。None は省略）"},
#  "戻り値":"(幅, 高さ) の tuple、または省略の場合は None",
#  "副作用":"なし",
#  "エラー":{"ValueError":"組でない・長さが 2 でない・要素が int でない・bool・1 より小さい場合"}}
def _check_size(size):
    # 省略された寸法は後で行を出さないため None のまま返す
    if size is None:
        return None
    if not isinstance(size, (tuple, list)) or len(size) != 2:
        raise ValueError("size は幅と高さの組で指定してください")
    width, height = size
    # 幅と高さは別々に確かめる（bool は int の派生なので先に除く）
    for name, value in (("幅", width), ("高さ", height)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{name}は整数で指定してください")
        if value < 1:
            raise ValueError(f"{name}は 1 以上で指定してください")
    return (width, height)


# {"責務":{"build_image_prompt":"主題・画風・寸法から、画像生成の指示文を決定的に作る"},
#  "処理":["主題を検査し、改行や連続する空白を一つの空白にまとめる","画風と寸法を検査する（省略は None）","主題の文に、画風と寸法があれば行を足す","一行の文字列にして返す"],
#  "引数":{"subject":"画像の主題（空不可の文字列）","style":"画風・用途（例: 写真風・イラスト・図）。省略可","size":"(幅, 高さ) の int の組（各 1 以上）。省略可"},
#  "戻り値":"指示文の文字列。同じ入力なら必ず同じ文字列になる",
#  "副作用":"なし",
#  "エラー":{"ValueError":"subject が文字列でない・空、style が文字列でないまたは空白だけ、size が幅と高さの 1 以上の int の組でない場合"}}
def build_image_prompt(subject, style=None, size=None):
    # 三つの項目を先に検査し、一つでも誤りがあれば指示文を作らない
    text = _check_subject(subject)
    got_style = _check_style(style)
    got_size = _check_size(size)
    # 主題の改行や連続する空白は一つの空白にまとめ、一行の指示文にする
    line = " ".join(text.split())
    parts = [f"{line}。"]
    if got_style is not None:
        parts.append(f"画風: {got_style}。")
    if got_size is not None:
        width, height = got_size
        parts.append(f"寸法: 幅{width}px × 高さ{height}px。")
    return "".join(parts)
