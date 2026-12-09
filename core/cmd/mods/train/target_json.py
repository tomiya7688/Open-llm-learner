# 構造化 Target の検査。JSONL の各行の target が、JSON として読め、必要なキーと型を持つかを学習の前に確かめる。
# {"責務":{"target_json_check":"JSONL の target を検査し、形式・必要なキー・型の誤りを行番号つきで報告する"},
#  "処理":["各行を JSON として読む","target を取り出し、文字列なら JSON として読み直す","target がオブジェクトで、必要なキーがあり、型が一致するかを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（読むだけ）"}}
import json

MAX_ISSUES = 20
TYPE_NAMES = {
    "string": str,
    "number": (int, float),
    "boolean": bool,
    "array": list,
    "object": dict,
}


# {"責務":{"_type_ok":"値が指定した型の名前に合うかを返す"},"引数":{"value":"調べる値","name":"型の名前"},"戻り値":"合えば True","エラー":"未知の型名は ValueError"}
def _type_ok(value, name):
    if name not in TYPE_NAMES:
        raise ValueError(f"未知の型名です: {name}")
    # bool は int の一種なので、number では除く
    if name == "number" and isinstance(value, bool):
        return False
    return isinstance(value, TYPE_NAMES[name])


# {"責務":{"_parse_target":"target を JSON オブジェクトとして取り出す。文字列なら JSON として読み直す"},"引数":{"raw":"target の値"},"戻り値":"(オブジェクト, 誤りの文) の組","エラー":"なし"}
def _parse_target(raw):
    value = raw
    if isinstance(raw, str):
        try:
            value = json.loads(raw)
        except ValueError:
            return None, "target が JSON として読めません"
    if not isinstance(value, dict):
        return None, "target は JSON オブジェクトである必要があります"
    return value, None


# {"責務":{"target_json_check":"JSONL の target を検査し、報告の辞書を返す（op: target_json_check）"},
#  "引数":{"req":"dataset（JSONL のパス）・required_keys（任意。必要なキーの一覧）・types（任意。キーから型の名前への対応。string・number・boolean・array・object）"},
#  "戻り値":{"ok":"阻害する誤りが無いか","rows":"検査した行数","errors":"阻害する誤り（最大 20 件）","valid":"誤りの無い行数"},
#  "エラー":"データを読めない・形式が不正な時は ValueError（INVALID_INPUT）"}
def target_json_check(req):
    path = req.get("dataset")
    if not isinstance(path, str) or not path:
        raise ValueError("dataset は空でない文字列で指定してください")
    required = req.get("required_keys") or []
    types = req.get("types") or {}
    if not isinstance(required, list) or not all(isinstance(k, str) for k in required):
        raise ValueError("required_keys は文字列の一覧で指定してください")
    if not isinstance(types, dict):
        raise ValueError("types はキーから型の名前への対応で指定してください")
    for key, name in types.items():
        if name not in TYPE_NAMES:
            raise ValueError(f"types の型名が未知です: {key}={name}")
    try:
        with open(path, encoding="utf-8") as f:
            lines = [ln for ln in f if ln.strip()]
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not lines:
        raise ValueError("データが空です")

    errors = []
    valid = 0
    for n, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
        except ValueError:
            errors.append(f"{n} 行目: JSON として読めません")
            continue
        if not isinstance(row, dict) or "target" not in row:
            errors.append(f"{n} 行目: target がありません")
            continue
        target, problem = _parse_target(row["target"])
        if problem:
            errors.append(f"{n} 行目: {problem}")
            continue
        row_ok = True
        for key in required:
            if key not in target:
                errors.append(f"{n} 行目: 必要なキー「{key}」がありません")
                row_ok = False
        for key, name in types.items():
            if key in target and not _type_ok(target[key], name):
                errors.append(f"{n} 行目: 「{key}」は {name} である必要があります")
                row_ok = False
        if row_ok:
            valid += 1
    return {
        "ok": not errors,
        "rows": len(lines),
        "errors": errors[:MAX_ISSUES],
        "valid": valid,
    }
