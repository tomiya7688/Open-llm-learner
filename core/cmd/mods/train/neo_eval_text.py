# Neo の評価の判定結果を、名前ごとの日本語の 1 行の文字列にする純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 判定の verdict は「差あり」と「保留」の 2 種に限り、それ以外は ValueError にする
# 判断: 各判定は verdict と reason を持つ辞書とし、欠けたら ValueError、型が違えば TypeError にする
# 判断: 名前は文字列に限り、並べ替えてから 1 件ずつ行にする
# 判断: 行の形は「<名>: <verdict>（<reason>）」とする

from __future__ import annotations

# 判定として許す verdict
_ALLOWED_VERDICTS = ("差あり", "保留")


# {"責務":{"eval_lines":"名前ごとの判定結果を、日本語の 1 行ずつの文字列の一覧にする"},
#  "処理":["judgements が辞書か確かめ、違えば TypeError にする","名前が全て文字列か確かめる","名前の順に並べ、各判定が辞書で verdict と reason を持つか確かめる","verdict が許された値か確かめ、違えば ValueError にする","「<名>: <verdict>（<reason>）」の行を作る"],
#  "引数":{"judgements":"{名: {\"verdict\": str, \"reason\": str}} の辞書"},
#  "戻り値":"名前の順に並んだ 1 行ずつの文字列のリスト。空なら []",
#  "副作用":"なし（引数の辞書は変えない）",
#  "エラー":{"TypeError":"judgements が辞書でない時、名前が文字列でない時、判定が辞書でない時、verdict や reason が文字列でない時","ValueError":"verdict が「差あり」「保留」以外の時、verdict や reason が無い時"},
#  "補足":["空の辞書を渡すと [] を返す"]}
def eval_lines(judgements: dict) -> list[str]:
    # 判定の辞書の型を確かめる
    if not isinstance(judgements, dict):
        raise TypeError("judgements は辞書で指定してください")

    # 名前は並べ替えられるよう文字列に限る
    for name in judgements:
        if not isinstance(name, str):
            raise TypeError("名前は文字列で指定してください: " + repr(name))

    lines = []
    for name in sorted(judgements):
        item = judgements[name]
        label = "judgements[" + repr(name) + "]"
        if not isinstance(item, dict):
            raise TypeError(label + " は辞書で指定してください")
        for key in ("verdict", "reason"):
            if key not in item:
                raise ValueError(label + " に " + key + " がありません")
            if not isinstance(item[key], str):
                raise TypeError(label + "." + key + " は文字列で指定してください")

        verdict = item["verdict"]
        if verdict not in _ALLOWED_VERDICTS:
            raise ValueError(label + ".verdict は「差あり」か「保留」で指定してください: " + verdict)

        lines.append(name + ": " + verdict + "（" + item["reason"] + "）")

    return lines
