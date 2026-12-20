"""検査済みの文書ルールの規則表から、言語ルールを教える学習用テキストを作る純粋関数を提供するモジュール。

規則表の形と整合性は rule_table_check.check_rule_table で確かめ、
問題があれば ValueError にする。出力は例文を 1 行に 1 文ずつ並べた list。
標準ライブラリと rule_table_check だけに依存する。
"""

from rule_table_check import check_rule_table


# build_rule_corpus
# {
#   "責務": "検査済みの規則表から、各規則の例文を並べた学習用のテキスト行の list を作る。",
#   "処理": [
#     "examples_per_rule が 0 以上の int（bool を除く）でなければ ValueError にする。",
#     "check_rule_table で規則表を検査し、問題があれば問題点を並べた ValueError にする。",
#     "規則を先頭から順に見て、各規則の examples を先頭から examples_per_rule 件まで取り出す。",
#     "取り出した例文は前後の空白を除いて、1 行 1 文の行として出力する。",
#     "同じ入力なら同じ順序・同じ内容の list を返す（規則の順と例文の順を保つ）。"
#   ],
#   "引数": {
#     "rules": "規則の list。各要素は {\"id\": str, \"text\": str, \"examples\": [str], \"counterexamples\": [str]} の dict。",
#     "examples_per_rule": "1 つの規則から取り出す例文の上限件数。0 以上の int。既定は 3。"
#   },
#   "戻り値": {
#     "lines": "学習用テキストの行の list。規則が空なら空の list。件数は規則ごとに min(examples_per_rule, その規則の例文数) の合計。"
#   },
#   "副作用": "なし。引数の rules とその要素は変更しない。",
#   "エラー": {
#     "ValueError": "examples_per_rule が 0 以上の int でない場合、または規則表の検査で問題が見つかった場合。"
#   },
#   "補足": "反例（counterexamples）は使わない。文の順は規則表の並びに従うため、同じ入力では必ず同じ出力になる。"
# }
def build_rule_corpus(rules: list[dict], examples_per_rule: int = 3) -> list[str]:
    # 件数の指定は 0 以上の整数だけを受け付ける。bool は int の一種なので別に除く。
    if isinstance(examples_per_rule, bool) or not isinstance(examples_per_rule, int):
        raise ValueError("examples_per_rule は int で指定してください")
    if examples_per_rule < 0:
        raise ValueError("examples_per_rule は 0 以上で指定してください")

    # 規則表の形と整合性を先に検査する。型の誤りは check_rule_table が ValueError にする。
    result = check_rule_table(rules)
    if not result["ok"]:
        raise ValueError("規則表に問題があります: " + " / ".join(result["errors"]))

    # 規則を先頭から順に見て、各規則の例文を上限件数まで行として並べる。
    lines: list[str] = []
    for rule in rules:
        for sentence in rule["examples"][:examples_per_rule]:
            lines.append(sentence.strip())
    return lines
