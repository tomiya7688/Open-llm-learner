# 文書ルールの学習データの生成（U3903）。ルール文と例文の入出力の組を、JSONL に書ける prompt と completion の組にする。
# {"責務":{"rule_dataset":"ルール文と例文の組を、prompt と completion の学習データの列にする"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"引数の型や値が不正な時"}}


# 空でない str かを確かめる。空白だけの文字列も空として扱う。
# {"責務":{"_check_str":"値が空でない str であることを確かめる"},
#  "処理":["str でなければ ValueError にする","strip した結果が空なら ValueError にする"],
#  "引数":{"name":"引数名（エラー文に使う）","value":"検査する値"},
#  "戻り値":[],"副作用":{"ファイル":"なし"},"エラー":{"ValueError":"str でない、または空の時"}}
def _check_str(name, value):
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{name} は空でない str にしてください")


# 1つのルールを、例文の数だけの prompt と completion の組にして result へ足す。
# {"責務":{"_pairs_of_rule":"1つのルールの各例文を、prompt と completion の組にする"},
#  "処理":["rule の dict と examples を検査する（examples は空でない list）","各例文の input と output を検査する","ルール文と入力をつないで prompt にし、output を completion にする"],
#  "引数":{"rule":"ルールの dict（{\"rule\": str, \"examples\": list}）","result":"組を足す先の列（list of dict）"},
#  "戻り値":[],"副作用":{"result":"組の dict を例文の数だけ末尾に足す"},
#  "エラー":{"ValueError":"rule が dict でない、examples が空または list でない、例文の形や値が不正な時"}}
def _pairs_of_rule(rule, result):
    if not isinstance(rule, dict):
        raise ValueError("rules の要素は dict にしてください")
    text = rule.get("rule")
    _check_str("rule", text)
    examples = rule.get("examples")
    if not isinstance(examples, list) or len(examples) == 0:
        raise ValueError("examples は空でない list にしてください")
    for ex in examples:
        if not isinstance(ex, dict):
            raise ValueError("examples の要素は dict にしてください")
        _check_str("input", ex.get("input"))
        _check_str("output", ex.get("output"))
        result.append({
            "prompt": "ルール: " + text + "\n入力: " + ex["input"],
            "completion": ex["output"],
        })


# ルールの列を、例文ごとの prompt と completion の組の列にする。
# {"責務":{"rule_pairs":"ルール文と例文から、例文ごとの prompt と completion の組の列を作る"},
#  "処理":["rules が list か確かめる","各ルールを _pairs_of_rule で組にする","組を例文の順に並べて返す"],
#  "引数":{"rules":"ルールの列（list of {\"rule\": str, \"examples\": [{\"input\": str, \"output\": str}]}）"},
#  "戻り値":{"pairs":"学習データの列（list of {\"prompt\": str, \"completion\": str}）。prompt は「ルール: 」「\\n入力: 」で作る"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"rules が list でない、ルールに例文がない、または空の文字列を含む時"}}
def rule_pairs(rules):
    if not isinstance(rules, list):
        raise ValueError("rules は list にしてください")
    pairs = []
    for rule in rules:
        _pairs_of_rule(rule, pairs)
    return pairs
