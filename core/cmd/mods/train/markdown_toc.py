# Markdown の目次の作成（U3105）。見出しを読んで、段とアンカーを決め、目次の Markdown を作る純粋関数。外部通信はしない。
# {"責務":{"module":"Markdown の見出しから目次の一覧と目次の Markdown 文字列を作る"},
#  "処理":["build_toc で行を読み、コードブロックの外の見出しを集める","見出しごとにアンカーを作り、重複に番号を付ける","一覧から目次の Markdown を組み立てる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

import re


# 見出しの行の形。行頭の空白の後に # を 1〜6 個、その後に空白があり、続いて見出しの文字がある
HEADING_RE = re.compile(r"^\s*(#{1,6})\s+(.*)$")
# アンカーに残す文字。英小文字・数字・ハイフン・ひらがな・カタカナ（中黒などの記号を除く）・漢字
ANCHOR_DROP_RE = re.compile(
    r"[^0-9a-z\-ぁ-ゖゝ-ゟァ-ヺー-ヿ一-鿿]"
)


# {"責務":{"make_anchor":"見出しの文字列から、重複を考えない基本のアンカーを作る"},
#  "処理":["前後の空白を除く","小文字にする","空白を一文字ずつ - に置き換える","残す文字以外を取り除く"],
#  "引数":{"title":"見出しの文字列（# の後ろの部分）"},
#  "戻り値":{"anchor":"基本のアンカー（空になることもある）"},
#  "エラー":{},
#  "補足":["見出しの文字は書き換えず、アンカーだけを作る"]}
def make_anchor(title):
    # 前後の空白を除き、小文字にする
    text = title.strip().lower()
    # 空白は一文字ずつ - に置き換える
    text = re.sub(r"\s", "-", text)
    # 残す文字以外（記号など）を取り除く
    return ANCHOR_DROP_RE.sub("", text)


# {"責務":{"build_toc":"Markdown の見出しから目次の一覧と目次の Markdown 文字列を作る"},
#  "処理":["markdown が文字列か検査する","行ごとに読み、``` で始まる区間の中は見出しにしない","見出しの段・文字・アンカーを一覧に入れる","同じアンカーが重なれば -1, -2 の番号を付ける","一覧から目次の Markdown を組み立てる"],
#  "引数":{"markdown":"Markdown の文字列"},
#  "戻り値":{"entries":"[{\"level\": 段（1〜6）, \"title\": 見出しの文字, \"anchor\": アンカー}] の一覧","toc":"目次の Markdown 文字列（各行は \"  \" * (段-1) + \"- [title](#anchor)\"、改行で連結）"},
#  "エラー":{"ValueError":"markdown が文字列でない時"},
#  "補足":["見出しの文字が空の行（# だけ）は見出しにしない","重複番号は、既出回数を使い、それでも既に使われている名前なら次の番号に進める"]}
def build_toc(markdown):
    # 入力の型を検査する
    if not isinstance(markdown, str):
        raise ValueError("markdown は文字列にしてください")

    entries = []
    # 基本のアンカーごとの既出回数
    counts = {}
    # 既に使ったアンカーの集合（番号付きの名前との衝突を防ぐ）
    used = set()
    # コードブロックの中かどうか
    in_fence = False

    for line in markdown.splitlines():
        # ``` で始まる行で区間を切り替える（区間の中の行は見出しにしない）
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        match = HEADING_RE.match(line)
        if match is None:
            continue
        title = match.group(2).strip()
        # 見出しの文字が空なら見出しにしない
        if title == "":
            continue

        level = len(match.group(1))
        base = make_anchor(title)

        # 既出回数を使って番号を付ける。使用済みの名前とは重ならないように進める
        n = counts.get(base, 0)
        anchor = base if n == 0 else f"{base}-{n}"
        while anchor in used:
            n += 1
            anchor = f"{base}-{n}"
        # 次に同じ基本名が来た時の番号のため、既出回数を一つ進める
        counts[base] = n + 1
        used.add(anchor)

        entries.append({"level": level, "title": title, "anchor": anchor})

    # 一覧から目次の Markdown を組み立てる
    lines = [
        "  " * (e["level"] - 1) + f"- [{e['title']}](#{e['anchor']})"
        for e in entries
    ]
    return entries, "\n".join(lines)
