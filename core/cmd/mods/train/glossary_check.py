"""用語集（原語→訳語）に従って対訳の訳語が使われているかを検査する純粋関数を提供するモジュール。

画面・学習本体からは呼び出さず、単体で検査できる判定だけを持つ。
標準ライブラリのみに依存する。
"""


# check_glossary
# {
#   "責務": "各対訳について、原語が source に含まれるのに、用語集の訳語が target に含まれない組を見つける。",
#   "処理": "引数を検証し、対訳を先頭から順に見る。用語集の原語ごとに source への出現を確認し、出現するなら target に訳語が含まれるかを確認する。訳語が無い組を missing に記録する。missing が空なら ok を True にする。",
#   "引数": {
#     "pairs": "対訳の列。各要素は {\"source\": str, \"target\": str} の dict。",
#     "glossary": "用語集。キーは原語（空でない str）、値は訳語（空でない str）の dict。"
#   },
#   "戻り値": {
#     "ok": "missing が空なら True、1件以上あれば False。",
#     "missing": "訳されていない組の列。各要素は {\"index\": pairs の 0 始まりの位置, \"term\": 原語}。pairs の順、同じ対訳内は用語集の順。"
#   },
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "pairs が list でない、glossary が dict でない、対訳の要素が dict でない・キーが source と target の2つでない・値が str でない、用語集のキーまたは値が str でない・空文字列の場合は ValueError。",
#   "補足": "訳語が target に含まれるかは部分文字列の一致で判定する。訳語以外の別の訳し方が使われていても、訳語が無い組だけを検出する。"
# }
def check_glossary(pairs: list[dict], glossary: dict) -> dict:
    # 引数の型と中身を先に検証し、不正な値は判定に使わない。
    if not isinstance(pairs, list):
        raise ValueError("pairs は list で指定してください")
    if not isinstance(glossary, dict):
        raise ValueError("glossary は dict で指定してください")

    # 用語集のキーと値は空でない文字列だけを受け付ける。
    for term, translation in glossary.items():
        if not isinstance(term, str) or term == "":
            raise ValueError("glossary のキーは空でない str で指定してください")
        if not isinstance(translation, str) or translation == "":
            raise ValueError("glossary の値は空でない str で指定してください")

    # 対訳の要素は source と target の2キーだけを持つ dict に限る。
    for pair in pairs:
        if not isinstance(pair, dict):
            raise ValueError("pairs の要素は dict で指定してください")
        if set(pair.keys()) != {"source", "target"}:
            raise ValueError("pairs の要素のキーは source と target だけにしてください")
        if not isinstance(pair["source"], str) or not isinstance(pair["target"], str):
            raise ValueError("pairs の source と target は str で指定してください")

    # 訳されていない組を記録する領域。
    missing = []
    # 対訳を先頭から順に見て、原語の出現と訳語の有無を確かめる。
    for index, pair in enumerate(pairs):
        source = pair["source"]
        target = pair["target"]
        for term, translation in glossary.items():
            # 原語が source に無い組は、用語集の対象外なので見ない。
            if term not in source:
                continue
            # 訳語が target に含まれていれば、用語集どおりに訳されている。
            if translation in target:
                continue
            missing.append({"index": index, "term": term})

    # 1件も無ければ ok とする。
    return {"ok": len(missing) == 0, "missing": missing}
