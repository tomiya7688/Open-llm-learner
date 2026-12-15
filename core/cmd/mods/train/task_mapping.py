# Task 定義・Dataset Mapping・プリセット推薦（U851）。用途の名前と入力・出力の種類を検査し、列の対応を付け替え、種類が一致するプリセットを推薦する。
# {"責務":{"module":"Task の定義（name・input_kind・output_kind）を検査し、学習データの列の対応を Contract に合わせ、種類の一致でプリセットを推薦する"},
#  "処理":["Task の必須項目と種類を検査する（未知は拒否）","列の対応（元の列 → inputs.名前 か targets.名前）で行を移し、Contract の列の検査を使う","Task の種類の組が一致するプリセットを推薦する（一致が無ければ空）"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"map_dataset が検査のため一時フォルダに移した行を書く（終了時に消す）"},
#  "エラー":"Task・mapping・Contract の誤りは trainer.InputError"}
import json
import os
import tempfile

import contract_columns
import dataset_map
import presets

INPUT_KINDS = ("text", "text_pair", "image")  # 入力の種類（text_pair は質問と候補の組）
OUTPUT_KINDS = ("text", "label", "ranking", "image")  # 出力の種類（ranking は候補の順位）
TASK_KEYS = ("name", "input_kind", "output_kind")  # Task に書ける項目（必須）

# プリセットの種類（入力・出力）。presets.PRESETS には種類の項目が無いため、ここで対応を決める。
# 種類が書かれていないプリセットは推薦されない（test_task_mapping で全件の対応を確かめる）。
PRESET_KINDS = {
    "chat-tiny": ("text", "text"),
    "classify-short": ("text", "label"),
    "name-generator": ("text", "text"),
    "code-tiny": ("text", "text"),
    "size-small": ("text", "text"),
    "size-medium": ("text", "text"),
    "size-large": ("text", "text"),
    "character": ("text", "text"),
    "calc": ("text", "text"),
    "easy-japanese": ("text", "text"),
    "polite-japanese": ("text", "text"),
    "code-edit": ("text", "text"),
    "coding-lora": ("text", "text"),
    "game-help": ("text", "label"),
    "lora-base": ("text", "text"),
    "translate": ("text", "text"),
    "translate-fast": ("text", "text"),
    "translate-careful": ("text", "text"),
    "proofread": ("text", "text"),
    "proofread-fast": ("text", "text"),
    "proofread-careful": ("text", "text"),
    "annotate": ("text", "text"),
    "annotate-fast": ("text", "text"),
    "annotate-careful": ("text", "text"),
    "search-fast": ("text_pair", "ranking"),
    "search-standard": ("text_pair", "ranking"),
    "search-careful": ("text_pair", "ranking"),
    "judgment-fast": ("text", "label"),
    "judgment-standard": ("text", "label"),
    "judgment-careful": ("text", "label"),
}


# {"責務":{"validate_task":"Task の定義を検査し、正規化した辞書を返す。未知の種類・必須項目の欠落・未知の項目は拒否する"},
#  "引数":{"task":"name・input_kind・output_kind を持つ辞書"},
#  "戻り値":"検査した Task の辞書（同じ 3 項目）",
#  "エラー":"辞書でない・必須項目の欠落・未知の項目・未知の種類は trainer.InputError"}
def validate_task(task):
    import trainer  # 循環の読込みを避けるため、使う時に読む
    if not isinstance(task, dict):
        raise trainer.InputError("Task は辞書で指定してください")
    missing = [k for k in TASK_KEYS if k not in task]
    if missing:
        raise trainer.InputError(f"Task に必須の項目がありません: {', '.join(missing)}")
    unknown = sorted(set(task) - set(TASK_KEYS))
    if unknown:
        raise trainer.InputError(f"Task に未知の項目があります: {', '.join(unknown)}")
    name = task["name"]
    if not isinstance(name, str) or not name.strip():
        raise trainer.InputError("name は空でない文字列にしてください")
    if task["input_kind"] not in INPUT_KINDS:
        raise trainer.InputError(f"未知の input_kind です: {task['input_kind']!r}")
    if task["output_kind"] not in OUTPUT_KINDS:
        raise trainer.InputError(f"未知の output_kind です: {task['output_kind']!r}")
    return {"name": name, "input_kind": task["input_kind"], "output_kind": task["output_kind"]}


# {"責務":{"map_dataset":"学習データの行の列名を mapping に従って選び直し、Contract の列の検査（contract_check）を通す"},
#  "処理":["Contract の形と mapping を検査する（宛先は Contract の列だけ）","各行の元の列を宛先の名前へ移す（欠けた列・型に変換できない値は行番号で数える）","移した行を一時ファイルに書き、contract_check で検査する"],
#  "引数":{"rows":"学習データの行（辞書の一覧）","mapping":"元の列 → inputs.名前 か targets.名前（dataset_map と同じ書式）","contract":"inputs・targets の列と型"},
#  "戻り値":{"rows":"移した行の一覧","missing":"欠けた列の行番号（先頭 20 件）","bad_types":"型に変換できなかった行番号（先頭 20 件）","check":"contract_check の報告"},
#  "エラー":"Contract・mapping の誤り、または移せた行が 1 件も無い時は trainer.InputError"}
def map_dataset(rows, mapping, contract):
    import trainer  # 循環の読込みを避けるため、使う時に読む
    try:
        cols_in, cols_tg = contract_columns._columns(contract)
        plan = dataset_map._check_mapping(mapping)
    except ValueError as exc:
        raise trainer.InputError(str(exc)) from exc
    declared = {"inputs": cols_in, "targets": cols_tg}
    for _src, section, name, _cast in plan:
        if name not in declared[section]:
            raise trainer.InputError(f"宛先が Contract の列にありません: {section}.{name}")
    if not isinstance(rows, list) or not rows:
        raise trainer.InputError("rows は 1 行以上の一覧にしてください")
    out_rows, missing, bad_types = [], [], []
    for n, obj in enumerate(rows, 1):
        if not isinstance(obj, dict) or any(src not in obj for src, _s, _n, _c in plan):
            if len(missing) < dataset_map.MAX_ISSUES:
                missing.append(n)
            continue
        row, typed = {}, True
        for src, _section, name, cast in plan:
            try:
                row[name] = dataset_map._cast(obj[src], cast) if cast else obj[src]
            except ValueError:
                typed = False
                break
        if not typed:
            if len(bad_types) < dataset_map.MAX_ISSUES:
                bad_types.append(n)
            continue
        out_rows.append(row)
    if not out_rows:
        raise trainer.InputError("どの行も mapping で移せませんでした")
    # contract_check は JSONL のファイルを読むため、移した行を一時ファイルに書いて検査する
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "mapped.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            for row in out_rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        try:
            check = contract_columns.contract_check({"dataset": path, "contract": contract})
        except ValueError as exc:
            raise trainer.InputError(str(exc)) from exc
    return {"rows": out_rows, "missing": missing, "bad_types": bad_types, "check": check}


# {"責務":{"recommend_presets":"Task の入力・出力の種類の組が一致するプリセットの id を、プリセットの順に返す"},
#  "処理":["Task を validate_task で検査する","PRESET_KINDS の種類の組が Task と一致するプリセットを、presets.PRESETS の順に集める"],
#  "引数":{"task":"name・input_kind・output_kind を持つ辞書"},
#  "戻り値":"推薦するプリセットの id の一覧（一致が無ければ空の一覧）",
#  "エラー":"Task の誤りは trainer.InputError"}
def recommend_presets(task):
    checked = validate_task(task)
    want = (checked["input_kind"], checked["output_kind"])
    return [p["id"] for p in presets.PRESETS if PRESET_KINDS.get(p["id"]) == want]
