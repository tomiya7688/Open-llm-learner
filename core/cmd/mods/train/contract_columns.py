# 複数列の Contract の検査。JSONL の各行を、Contract の inputs と targets の列に対応づけ、欠けと型の違いを学習の前に確かめる。
# {"責務":{"contract_check":"JSONL の各行が Contract の inputs と targets の列を持ち、型が合うかを検査し、報告を返す"},
#  "処理":["Contract の inputs・targets と型の名前を読む","各行を JSON として読み、列の欠けと型の違いを行番号つきで数える","誤りの無い行を valid として数える"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（読むだけ）"}}
import json

import image_preflight

MAX_ISSUES = 20
TYPE_NAMES = {"string": str, "number": (int, float), "boolean": bool, "array": list, "object": dict, "image": list}
PATCH = 4  # 画像の縦横は 4 の倍数（img2txt の格子に合わせる）


# {"責務":{"_type_ok":"値が Contract の型の名前に合うかを返す"},"引数":{"value":"調べる値","name":"型の名前"},"戻り値":"合えば True","エラー":"未知の型名は ValueError"}
def _type_ok(value, name):
    if name not in TYPE_NAMES:
        raise ValueError(f"未知の型名です: {name}")
    if name == "number" and isinstance(value, bool):
        return False
    if name == "image":
        # 画像は矩形・4 の倍数・0〜255 の整数（image_preflight と同じ規則）
        shape = image_preflight.shape_of(value)
        return shape is not None and shape[0] % PATCH == 0 and shape[1] % PATCH == 0 and image_preflight.values_ok(value)
    return isinstance(value, TYPE_NAMES[name])


# {"責務":{"_columns":"Contract から列の名前と型の対応を取り出す。形が不正なら ValueError"},"引数":{"contract":"Contract の辞書"},"戻り値":"(inputs の対応, targets の対応)","エラー":"形が不正・型名が未知なら ValueError"}
def _columns(contract):
    if not isinstance(contract, dict):
        raise ValueError("contract はオブジェクトで指定してください")
    out = []
    for key in ("inputs", "targets"):
        cols = contract.get(key)
        if not isinstance(cols, dict) or not cols:
            raise ValueError(f"contract.{key} は 1 列以上のオブジェクトにしてください")
        spec = {}
        for name, col in cols.items():
            if not isinstance(col, dict) or col.get("type") not in TYPE_NAMES:
                raise ValueError(f"contract.{key}.{name} の型が不正です")
            spec[name] = col["type"]
        out.append(spec)
    return out[0], out[1]


# {"責務":{"contract_check":"JSONL を Contract の列に照らして検査し、報告の辞書を返す（op: contract_check）"},
#  "引数":{"req":"dataset（JSONL のパス）と contract（inputs・targets の列と型）"},
#  "戻り値":{"ok":"阻害する誤りが無いか","rows":"行数","valid":"誤りの無い行数","errors":"阻害する誤り（最大 20 件）"},
#  "エラー":"データ・Contract の形が不正な時は ValueError（INVALID_INPUT）"}
def contract_check(req):
    path = req.get("dataset")
    if not isinstance(path, str) or not path:
        raise ValueError("dataset は空でない文字列で指定してください")
    inputs, targets = _columns(req.get("contract"))
    try:
        with open(path, encoding="utf-8") as f:
            lines = [ln for ln in f if ln.strip()]
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not lines:
        raise ValueError("データが空です")
    errors, valid = [], 0
    for n, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
        except ValueError:
            errors.append(f"{n} 行目: JSON として読めません")
            continue
        if not isinstance(row, dict):
            errors.append(f"{n} 行目: 行はオブジェクトである必要があります")
            continue
        row_ok = True
        for side in (inputs, targets):
            for name, typ in side.items():
                if name not in row:
                    errors.append(f"{n} 行目: 列「{name}」がありません")
                    row_ok = False
                elif not _type_ok(row[name], typ):
                    errors.append(f"{n} 行目: 列「{name}」は {typ} である必要があります")
                    row_ok = False
        if row_ok:
            valid += 1
    return {"ok": not errors, "rows": len(lines), "valid": valid, "errors": errors[:MAX_ISSUES]}
