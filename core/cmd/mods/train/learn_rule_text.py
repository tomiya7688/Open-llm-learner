"""学習規則（試す・標準・慎重）の説明文を一箇所に集める。

画面と CLI は、ここの文言をそのまま使う。規則名は presets.py の RULES の id と一致させる。
"""

# 規則名（presets.py の RULES の id）と、一行の説明の対応。説明は一行の日本語で書く。
_RULE_TEXT = {
    "rule-quick": "試す: 短い学習で動作を確かめる。学習率は大きめで、時間と資源は最も少なく済む。",
    "rule-standard": "標準: 既定の学習規則。学習時間と品質のつり合いがとれている。",
    "rule-careful": "慎重: 学習率を小さくし、長く学習する。時間と資源は最も多くかかるが、途中の失敗が少ない。",
}


# {"責務":{"learn_rule_description":"学習規則の名前から、その違いを示す一行の日本語を返す"},
#  "処理":["_RULE_TEXT から規則名に対応する説明を取り出す","知らない規則名は ValueError にする"],
#  "引数":{"rule_id":"規則名（rule-quick・rule-standard・rule-careful のいずれか）"},
#  "戻り値":{"text":"説明の一行（空でない日本語の文字列）"},
#  "副作用":{},"エラー":{"ValueError":"rule_id が既存の規則名に無い時"}}
def learn_rule_description(rule_id):
    # 規則名が無ければ、既定の値へ置き換えず、そのまま誤りにする
    if rule_id not in _RULE_TEXT:
        raise ValueError(f"未知の学習規則です: {rule_id}")
    return _RULE_TEXT[rule_id]
