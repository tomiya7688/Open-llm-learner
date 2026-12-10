# 言語ルール・文書ルールの教師データ（U266）。ルールに合う例だけで教師データを作り、生成結果がルールに合う割合を測る。
# {"責務":{"module":"文書ルールの検査、ルールに合う例だけの教師データ作成、生成結果のルール適合率の評価"},
#  "処理":["ルールごとに違反を調べる","違反する例は教師データに入れず拒否する","生成結果を検査し、違反の種類ごとの件数と適合率を返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"build は教師データの .txt を書く"}}
import os

import trainer

RULE_KEYS = ("max_line_chars", "must_start_with", "must_end_with", "must_contain", "forbidden")
MAX_EXAMPLES = 2000
MAX_PROMPTS = 200


def check_rules(rules):
    # {"責務":{"check_rules":"ルールの辞書を検査して既定を補う"},"引数":{"rules":"ルールの辞書"},"戻り値":{"rules":"検査済みのルール"},"エラー":{"ValueError":"未知の鍵・型・範囲の誤り"}}
    if not isinstance(rules, dict) or not rules:
        raise ValueError("rules は 1 つ以上の規則を持つ辞書にしてください")
    unknown = set(rules) - set(RULE_KEYS)
    if unknown:
        raise ValueError(f"未知の規則です: {', '.join(sorted(unknown))}")
    out = {}
    if "max_line_chars" in rules:
        m = rules["max_line_chars"]
        if isinstance(m, bool) or not isinstance(m, int) or not 1 <= m <= 1000:
            raise ValueError("max_line_chars は 1 から 1000 の整数にしてください")
        out["max_line_chars"] = m
    for key in ("must_start_with", "must_end_with"):
        if key in rules:
            if not isinstance(rules[key], str) or not rules[key]:
                raise ValueError(f"{key} は空でない文字列にしてください")
            out[key] = rules[key]
    for key in ("must_contain", "forbidden"):
        if key in rules:
            v = rules[key]
            if not isinstance(v, list) or len(v) > 20 or not all(isinstance(x, str) and x for x in v):
                raise ValueError(f"{key} は 20 個までの空でない文字列の配列にしてください")
            out[key] = v
    return out


def violations(text, rules):
    # {"責務":{"violations":"文字列がルールに違反する種類の列を返す"},"引数":{"text":"検査する文字列","rules":"検査済みのルール"},"戻り値":{"names":"違反した規則の名前の列（空なら適合）"}}
    names = []
    rules = check_rules(rules)
    if "max_line_chars" in rules and any(len(line) > rules["max_line_chars"] for line in text.split("\n")):
        names.append("max_line_chars")
    if "must_start_with" in rules and not text.startswith(rules["must_start_with"]):
        names.append("must_start_with")
    if "must_end_with" in rules and not text.rstrip().endswith(rules["must_end_with"]):
        names.append("must_end_with")
    if "must_contain" in rules and not all(s in text for s in rules["must_contain"]):
        names.append("must_contain")
    if "forbidden" in rules and any(s in text for s in rules["forbidden"]):
        names.append("forbidden")
    return names


def build_dataset(req):
    # {"責務":{"build_dataset":"ルールに合う例だけを、区切りの空行つきの教師データ（.txt）にする（op: rules_build）"},"処理":["規則を検査する","例ごとに違反を調べ、違反は拒否して件数に入れる","合う例だけを空行で区切って書く"],"引数":{"req":"examples（文字列の配列、最大 2000）・rules・out（出力の .txt）"},"戻り値":{"written":"書いた例の数","rejected":"違反で入れなかった例の数","out":"出力の .txt のパス"},"副作用":{"ファイル":"out を書く"},"エラー":{"ValueError":"入力・規則が不正な時、または合う例が 1 つも無い時"}}
    rules = check_rules(req.get("rules"))
    examples = req.get("examples")
    if not isinstance(examples, list) or not 1 <= len(examples) <= MAX_EXAMPLES or not all(
            isinstance(x, str) and x for x in examples):
        raise ValueError(f"examples は 1 から {MAX_EXAMPLES} 個の空でない文字列の配列にしてください")
    out = trainer.need_str(req, "out")
    kept = [x for x in examples if not violations(x, rules)]
    if not kept:
        raise ValueError("ルールに合う例が 1 つもありません")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n\n".join(kept) + "\n")
    return {"written": len(kept), "rejected": len(examples) - len(kept), "out": out}


def evaluate(req):
    # {"責務":{"evaluate":"プロンプトごとに生成し、ルールに合う割合と違反の種類ごとの件数を返す（op: rules_evaluate）"},"処理":["規則を検査する","プロンプトごとに生成する","違反の種類ごとに件数を数え、適合率を計算する"],"引数":{"req":"model_dir・prompts（文字列の配列、最大 200）・rules・max_new_tokens（既定 80）・device"},"戻り値":{"pass_rate":"適合した割合","total":"プロンプトの数","violations":"違反の種類ごとの件数"},"エラー":{"ValueError":"入力・規則が不正な時"}}
    rules = check_rules(req.get("rules"))
    prompts = req.get("prompts")
    if not isinstance(prompts, list) or not 1 <= len(prompts) <= MAX_PROMPTS or not all(
            isinstance(x, str) and x for x in prompts):
        raise ValueError(f"prompts は 1 から {MAX_PROMPTS} 個の空でない文字列の配列にしてください")
    model_dir = trainer.need_str(req, "model_dir")
    max_new = req.get("max_new_tokens", 80)
    if isinstance(max_new, bool) or not isinstance(max_new, int) or not 1 <= max_new <= 500:
        raise ValueError("max_new_tokens は 1 から 500 の整数にしてください")
    device = req.get("device", "cpu")
    counts, passed = {}, 0
    for p in prompts:
        text = trainer.generate({"model_dir": model_dir, "prompt": p, "max_new_tokens": max_new,
                                 "device": device})["text"]
        names = violations(text, rules)
        if not names:
            passed += 1
        for n in names:
            counts[n] = counts.get(n, 0) + 1
    return {"pass_rate": passed / len(prompts), "total": len(prompts), "violations": counts}
