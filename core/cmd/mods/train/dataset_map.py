# Dataset Mapping。元のデータの列を Contract の inputs と targets へ対応づけた JSONL を作り、contract_check で検査する。
# {"責務":{"module":"元の JSONL の列を mapping に従って inputs・targets へ移し、contract_check の入力を作る"},
#  "処理":["mapping の宛先（inputs.名前・targets.名前）を検査する","各行の元の列を宛先へ移す（欠けた列は行番号つきで数える）","移した行を out_path に書き、contract_check で検査する"],
#  "引数":{"req":"dataset・mapping（元の列 → inputs.名前 か targets.名前）・contract・out_path"},
#  "戻り値":{"mapped":"移せた行数","missing":"欠けた列の行番号（先頭 20 件）","check":"contract_check の報告"},
#  "副作用":{"ファイル":"out_path に移した JSONL を書く"},"エラー":"入力の誤りは ValueError（INVALID_INPUT）"}
import json

import contract_columns

MAX_ISSUES = 20
SECTIONS = ("inputs", "targets")


# {"責務":{"_destination":"宛先の文字列（inputs.名前・targets.名前）を（区分, 名前）に分ける"},
#  "引数":{"dest":"宛先の文字列"},"戻り値":"（区分, 名前）の組","エラー":"形が違う場合は ValueError"}
def _destination(dest):
    if not isinstance(dest, str) or "." not in dest:
        raise ValueError(f"宛先は inputs.名前 か targets.名前で書いてください: {dest!r}")
    section, name = dest.split(".", 1)
    if section not in SECTIONS or not name or "." in name:
        raise ValueError(f"宛先は inputs・targets のどちらかで始めてください: {dest!r}")
    return section, name


# {"責務":{"_check_mapping":"mapping の形を検査し、宛先の重複を拒否する"},
#  "引数":{"mapping":"元の列 → 宛先の辞書"},"戻り値":"（元の列, 区分, 名前）の一覧","エラー":"空・形の誤り・宛先の重複は ValueError"}
def _check_mapping(mapping):
    if not isinstance(mapping, dict) or not mapping:
        raise ValueError("mapping は空でない辞書で指定してください")
    seen, plan = set(), []
    for src, dest in mapping.items():
        if not isinstance(src, str) or not src:
            raise ValueError("元の列の名前は空でない文字列にしてください")
        section, name = _destination(dest)
        # 検査（contract_check）は列の名前で行うため、区分が違っても同じ名前は重複とする
        if name in seen:
            raise ValueError(f"宛先が重複しています: {section}.{name}")
        seen.add(name)
        plan.append((src, section, name))
    return plan


# {"責務":{"dataset_map":"元の JSONL を mapping で移し、移した JSONL を Contract で検査する（op: dataset_map）"},
#  "処理":["mapping と contract の形を検査する","各行を読み、宛先の名前の列に値を移す","移した行を out_path に書き、contract_check を呼ぶ"],
#  "引数":{"req":"dataset・mapping・contract・out_path"},
#  "戻り値":{"mapped":"移せた行数","missing":"欠けた列の行番号","check":"contract_check の結果"},
#  "副作用":{"ファイル":"out_path を書く"},"エラー":"入力や元の JSON の誤りは ValueError"}
def dataset_map(req):
    path, out_path = req.get("dataset"), req.get("out_path")
    if not isinstance(path, str) or not path:
        raise ValueError("dataset は空でない文字列で指定してください")
    if not isinstance(out_path, str) or not out_path:
        raise ValueError("out_path は空でない文字列で指定してください")
    plan = _check_mapping(req.get("mapping"))
    contract = req.get("contract")
    contract_columns._columns(contract)  # 形を先に検査する（不正な Contract は書き出さない）
    try:
        with open(path, encoding="utf-8") as f:
            lines = [ln for ln in f if ln.strip()]
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not lines:
        raise ValueError("データが空です")
    mapped, missing, out_rows = 0, [], []
    for n, line in enumerate(lines, 1):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            obj = None
        if not isinstance(obj, dict):
            if len(missing) < MAX_ISSUES:
                missing.append(n)
            continue
        # contract_check は列の名前で読むため、移した行は平らな列にする（区分は mapping の検査に使う）
        row = {}
        ok = True
        for src, _section, name in plan:
            if src not in obj:
                ok = False
                break
            row[name] = obj[src]
        if not ok:
            if len(missing) < MAX_ISSUES:
                missing.append(n)
            continue
        out_rows.append(row)
        mapped += 1
    if not out_rows:
        raise ValueError("どの行も mapping で移せませんでした")
    with open(out_path, "w", encoding="utf-8") as f:
        for row in out_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    check = contract_columns.contract_check({"dataset": out_path, "contract": contract})
    return {"mapped": mapped, "missing": missing, "check": check}
