# 分厚い検証（U571）。予測損失だけでなく、学習と検証の差・固定プロンプトの生成サンプル・用途の規則チェックを一つの報告にまとめる。
# {"責務":{"module":"チェックポイントごとの分厚い検証の計算と合否判定。生成は呼び出し側が渡す関数で行い、このモジュールは純粋に保つ"},
#  "処理":["設定の検査","学習と検証の損失の差の計算","固定プロンプトでの生成サンプル（乱数の種を固定）","文字列の規則チェック","まとめた合否と理由"],
#  "引数":{"cfg":"thick_validation の設定（prompts・max_new_tokens・seed・max_gap・rules）"},
#  "戻り値":"pass・gap・samples・rule_checks・reasons を含む辞書","副作用":"なし（純粋関数。生成関数が副作用を持つ場合を除く）",
#  "エラー":"入力の誤りは trainer.InputError"}
import math

import trainer

# 設定の既定値。分厚い検証は cfg に thick_validation が明示された時だけ動く。
DEFAULT_CFG = {"prompts": [], "max_new_tokens": 32, "seed": 0, "max_gap": None, "rules": {}}
RULE_KEYS = {"min_length", "max_length", "required_substrings", "forbidden_substrings", "max_repeat_ratio"}


# {"責務":{"_finite"},"引数":{"v":"値"},"戻り値":"bool を除く有限な数なら True"}
def _finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


# {"責務":{"_str_list"},"処理":["文字列の空でない配列に限る"],"引数":{"name":"項目名","v":"値"},"戻り値":"文字列の配列","エラー":"不正は InputError"}
def _str_list(name, v):
    if not isinstance(v, list) or any(not isinstance(s, str) or not s for s in v):
        raise trainer.InputError(f"{name} は空でない文字列の配列で指定してください")
    return list(v)


# {"責務":{"check_rules"},"処理":["未知の規則を拒否","長さは 0 以上の整数、割合は 0 から 1、文字列は空でない文字列の配列に限る","min_length が max_length を超えたら拒否"],
#  "引数":{"raw":"規則の辞書（None 可）"},"戻り値":"検査済みの規則の辞書","エラー":"不正は InputError"}
def check_rules(raw):
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise trainer.InputError("rules はオブジェクトで指定してください")
    unknown = set(raw) - RULE_KEYS
    if unknown:
        raise trainer.InputError(f"未知の規則があります: {sorted(unknown)}")
    out = {}
    for key, val in raw.items():
        if key in ("min_length", "max_length"):
            if isinstance(val, bool) or not isinstance(val, int) or val < 0:
                raise trainer.InputError(f"{key} は 0 以上の整数で指定してください")
            out[key] = val
        elif key == "max_repeat_ratio":
            if not _finite(val) or not (0 <= val <= 1):
                raise trainer.InputError("max_repeat_ratio は 0 から 1 の割合で指定してください")
            out[key] = float(val)
        else:
            out[key] = _str_list(key, val)
    if "min_length" in out and "max_length" in out and out["min_length"] > out["max_length"]:
        raise trainer.InputError("min_length は max_length 以下にしてください")
    return out


# {"責務":{"check_config"},"処理":["未知の項目を拒否","prompts は空でない文字列の空でない配列","max_new_tokens は正の整数、seed は整数、max_gap は正の有限数か None","rules を検査"],
#  "引数":{"raw":"利用者の設定"},"戻り値":"既定値に上書きした検査済みの設定","エラー":"不正は InputError"}
def check_config(raw):
    if not isinstance(raw, dict):
        raise trainer.InputError("thick_validation はオブジェクトで指定してください")
    unknown = set(raw) - set(DEFAULT_CFG)
    if unknown:
        raise trainer.InputError(f"未知の項目があります: {sorted(unknown)}")
    out = dict(DEFAULT_CFG)
    out.update(raw)
    out["prompts"] = _str_list("prompts", out["prompts"])
    if not out["prompts"]:
        raise trainer.InputError("prompts は1件以上指定してください")
    n = out["max_new_tokens"]
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise trainer.InputError("max_new_tokens は正の整数で指定してください")
    if isinstance(out["seed"], bool) or not isinstance(out["seed"], int):
        raise trainer.InputError("seed は整数で指定してください")
    g = out["max_gap"]
    if g is not None and (not _finite(g) or g <= 0):
        raise trainer.InputError("max_gap は正の有限な数か null で指定してください")
    out["rules"] = check_rules(out["rules"])
    return out


# {"責務":{"generalization_gap"},"処理":["検証の損失から学習の損失を引いた差と、その比を返す"],
#  "引数":{"train_loss":"学習の損失","valid_loss":"検証の損失"},"戻り値":"gap（差）と ratio（検証/学習。学習が 0 なら None）","エラー":"有限でない・負の損失は InputError"}
def generalization_gap(train_loss, valid_loss):
    for name, v in (("train_loss", train_loss), ("valid_loss", valid_loss)):
        if not _finite(v) or v < 0:
            raise trainer.InputError(f"{name} は 0 以上の有限な数で指定してください")
    ratio = valid_loss / train_loss if train_loss > 0 else None
    return {"train_loss": float(train_loss), "valid_loss": float(valid_loss),
            "gap": float(valid_loss - train_loss), "ratio": ratio}


# {"責務":{"sample_generations"},"処理":["各プロンプトを、プロンプトの位置で決めた種（seed + 位置）で生成関数に渡す","同じ入力なら同じ出力になる（生成関数が種で決まる限り）"],
#  "引数":{"generate":"generate(prompt, seed, max_new_tokens) -> 文字列","cfg":"検査済みの設定"},"戻り値":"{prompt, seed, text} の配列","エラー":"生成関数が文字列以外を返したら InputError"}
def sample_generations(generate, cfg):
    out = []
    for i, prompt in enumerate(cfg["prompts"]):
        seed = cfg["seed"] + i
        text = generate(prompt, seed, cfg["max_new_tokens"])
        if not isinstance(text, str):
            raise trainer.InputError("生成関数は文字列を返してください")
        out.append({"prompt": prompt, "seed": seed, "text": text})
    return out


# {"責務":{"repeat_ratio"},"処理":["文字の最頻値の割合を返す（空文字は 0）。同じ文字の繰り返しの検出に使う"],"引数":{"text":"文字列"},"戻り値":"0 から 1 の割合"}
def repeat_ratio(text):
    if not text:
        return 0.0
    counts = {}
    for ch in text:
        counts[ch] = counts.get(ch, 0) + 1
    return max(counts.values()) / len(text)


# {"責務":{"apply_rules"},"処理":["各サンプルに規則を当て、違反した規則名を集める","必須の文字列は全サンプルの生成文のどれかに含まれれば合格（サンプルごとではなく全体）"],
#  "引数":{"samples":"sample_generations の結果","rules":"検査済みの規則"},"戻り値":"規則ごとの {name, pass, detail} の配列"}
def apply_rules(samples, rules):
    checks = []
    texts = [s["text"] for s in samples]
    if "min_length" in rules:
        bad = [i for i, t in enumerate(texts) if len(t) < rules["min_length"]]
        checks.append({"name": "min_length", "pass": not bad, "detail": {"violations": bad}})
    if "max_length" in rules:
        bad = [i for i, t in enumerate(texts) if len(t) > rules["max_length"]]
        checks.append({"name": "max_length", "pass": not bad, "detail": {"violations": bad}})
    if "max_repeat_ratio" in rules:
        bad = [i for i, t in enumerate(texts) if repeat_ratio(t) > rules["max_repeat_ratio"]]
        checks.append({"name": "max_repeat_ratio", "pass": not bad, "detail": {"violations": bad}})
    if "forbidden_substrings" in rules:
        bad = sorted({w for w in rules["forbidden_substrings"] if any(w in t for t in texts)})
        checks.append({"name": "forbidden_substrings", "pass": not bad, "detail": {"found": bad}})
    if "required_substrings" in rules:
        miss = [w for w in rules["required_substrings"] if not any(w in t for t in texts)]
        checks.append({"name": "required_substrings", "pass": not miss, "detail": {"missing": miss}})
    return checks


# {"責務":{"thick_validate"},"処理":["設定を検査","差を計算し max_gap を超えたら不合格","固定プロンプトで生成し、規則を当てる","全部の合格で pass、理由を reasons に並べる"],
#  "引数":{"cfg":"生の設定","train_loss":"学習の損失","valid_loss":"検証の損失","generate":"生成関数"},
#  "戻り値":"pass・gap・samples・rule_checks・reasons を含む辞書","エラー":"入力の誤りは InputError"}
def thick_validate(cfg, train_loss, valid_loss, generate):
    cfg = check_config(cfg)
    gap = generalization_gap(train_loss, valid_loss)
    samples = sample_generations(generate, cfg)
    checks = apply_rules(samples, cfg["rules"])
    reasons = []
    if cfg["max_gap"] is not None and gap["gap"] > cfg["max_gap"]:
        reasons.append(f"学習と検証の差 {gap['gap']:.4f} が上限 {cfg['max_gap']} を超えました")
    reasons += [f"規則 {c['name']} に違反: {c['detail']}" for c in checks if not c["pass"]]
    return {"pass": not reasons, "gap": gap, "samples": samples, "rule_checks": checks, "reasons": reasons}
