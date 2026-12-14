# 社内資料の検索。外部へ送らず、標準ライブラリだけで文書の行を語句で探す。
# {"責務":{"module":"文書の一覧から、空白で区切った語の全部を含む行を探して返す"},
#  "処理":["query を空白で語に分ける","各文書を行に分け、大文字小文字を区別せずに語の全部を含む行を選ぶ","選んだ行ごとに件名・行番号・前後の一行を並べる"],
#  "補足":"外部の検索や通信は行わない。語の一致は部分一致で、形態素解析や同義語は扱わない。"}


# {"責務":{"_check_docs":"docs が {name, text} の一覧であることを確かめる"},
#  "引数":{"docs":"検査する文書の一覧"},
#  "戻り値":"なし",
#  "エラー":"docs が一覧でない、または要素が {name, text} の辞書でなければ TypeError"}
def _check_docs(docs):
    # 一覧（list）以外は受け付けない
    if not isinstance(docs, list):
        raise TypeError("docs は一覧（list）である必要があります")
    for doc in docs:
        # 各要素は name と text を持つ辞書であることを確かめる
        if not isinstance(doc, dict):
            raise TypeError("docs の各要素は辞書（name と text）である必要があります")
        if not isinstance(doc.get("name"), str) or not isinstance(doc.get("text"), str):
            raise TypeError("docs の各要素の name と text は文字列である必要があります")


# {"責務":{"search":"文書の一覧から、query の語の全部を含む行を探して返す"},
#  "処理":["docs の形を検査する","query を空白で語に分ける（語が無ければエラー）","各文書の行を小文字にして、語の全部を含む行を並べる"],
#  "引数":{"docs":"{name, text} の一覧。text は行に分けて検索する",
#         "query":"空白で区切った語。語の全部を含む行が一致する。大文字小文字は区別しない"},
#  "戻り値":"一致した行の一覧。各要素は {name, line_no（1 始まり）, line, context（{before, after}：前後の一行。無い時は空文字）}",
#  "副作用":"なし（入力を書き換えない）",
#  "エラー":"query が空（空白のみを含む）なら ValueError。docs の形が違えば TypeError"}
def search(docs, query):
    # 検索語が文字列でなければ受け付けない
    if not isinstance(query, str):
        raise TypeError("query は文字列である必要があります")
    _check_docs(docs)
    # 空白で区切った語を作り、語が一つも無ければ検索できないためエラーにする
    terms = [t.lower() for t in query.split()]
    if not terms:
        raise ValueError("query が空です")

    hits = []
    for doc in docs:
        lines = doc["text"].splitlines()
        for index, line in enumerate(lines):
            # 行を小文字にし、語の全部を含むかどうかを見る
            lowered = line.lower()
            if not all(term in lowered for term in terms):
                continue
            # 前後の一行を取る。先頭や末尾の行では空文字にする
            before = lines[index - 1] if index > 0 else ""
            after = lines[index + 1] if index + 1 < len(lines) else ""
            hits.append({
                "name": doc["name"],
                "line_no": index + 1,
                "line": line,
                "context": {"before": before, "after": after},
            })
    return hits
