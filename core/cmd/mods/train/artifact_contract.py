# モデル成果物のメタ情報（#65）と、学習の課題・データ・レシピの契約（#81）を、標準ライブラリだけで検査する純粋な関数群。
# ファイルは読まず、重みのハッシュも計算せず、変換も行わない。検査する辞書は呼び出し側が渡す。

import re

# 成果物の形式として認める値の集合
ARTIFACT_FORMATS = ("safetensors", "gguf", "onnx", "pt")
# 成果物の数値型として認める値の集合
ARTIFACT_DTYPES = ("fp32", "fp16", "bf16", "int8")

# SHA-256 の表記（小文字の16進64文字）を表す正規表現
_SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")


# {"責務":"成果物のメタ情報（形式・パラメータ数・数値型・SHA-256・ライセンス）の欠けや型の誤りを、問題の文として列挙する",
#  "処理":["辞書でなければ一件の問題として返す","必須の5項目について、有無・型・値の範囲を順に調べる","問題を日本語の文の列にして返す"],
#  "引数":{"meta":"成果物のメタ情報を表す辞書"},
#  "戻り値":"問題の文の list。問題が無ければ空の list",
#  "副作用":"なし",
#  "エラー":"例外は送出しない。欠けや型の誤りは戻り値の問題として返す"}
def validate_artifact(meta):
    # 辞書でない時は、以降の項目検査ができないので一件だけ返す
    if not isinstance(meta, dict):
        return ["成果物のメタ情報は辞書で指定してください"]
    problems = []

    # 形式は許可された列挙値のどれかでなければならない
    if "format" not in meta:
        problems.append("format が欠けています")
    elif not isinstance(meta["format"], str) or meta["format"] not in ARTIFACT_FORMATS:
        problems.append(f"format は {', '.join(ARTIFACT_FORMATS)} のいずれかで指定してください")

    # パラメータ数は 1 以上の整数（真偽値は整数として扱わない）
    if "params" not in meta:
        problems.append("params が欠けています")
    else:
        params = meta["params"]
        if isinstance(params, bool) or not isinstance(params, int):
            problems.append("params は整数で指定してください")
        elif params <= 0:
            problems.append("params は 1 以上で指定してください")

    # 数値型は許可された列挙値のどれかでなければならない
    if "dtype" not in meta:
        problems.append("dtype が欠けています")
    elif not isinstance(meta["dtype"], str) or meta["dtype"] not in ARTIFACT_DTYPES:
        problems.append(f"dtype は {', '.join(ARTIFACT_DTYPES)} のいずれかで指定してください")

    # SHA-256 は小文字の16進64文字でなければならない
    if "sha256" not in meta:
        problems.append("sha256 が欠けています")
    elif not isinstance(meta["sha256"], str) or not _SHA256_PATTERN.match(meta["sha256"]):
        problems.append("sha256 は小文字の16進数64文字で指定してください")

    # ライセンスは空でない文字列でなければならない
    if "license" not in meta:
        problems.append("license が欠けています")
    elif not isinstance(meta["license"], str) or meta["license"].strip() == "":
        problems.append("license は空でない文字列で指定してください")

    return problems


# {"責務":"学習の課題・データ・モデルレシピの契約の欠けや型の誤りを、問題の文として列挙する",
#  "処理":["辞書でなければ一件の問題として返す","task・dataset（name・license）・model（base）・steps を順に調べる","問題を日本語の文の列にして返す"],
#  "引数":{"recipe":"課題・データ・レシピを表す辞書"},
#  "戻り値":"問題の文の list。問題が無ければ空の list",
#  "副作用":"なし",
#  "エラー":"例外は送出しない。欠けや型の誤りは戻り値の問題として返す"}
def validate_recipe(recipe):
    # 辞書でない時は、以降の項目検査ができないので一件だけ返す
    if not isinstance(recipe, dict):
        return ["レシピは辞書で指定してください"]
    problems = []

    # 課題は空でない文字列
    if "task" not in recipe:
        problems.append("task が欠けています")
    elif not isinstance(recipe["task"], str) or recipe["task"].strip() == "":
        problems.append("task は空でない文字列で指定してください")

    # データセットは辞書で、name と license を文字列で持つ
    if "dataset" not in recipe:
        problems.append("dataset が欠けています")
    elif not isinstance(recipe["dataset"], dict):
        problems.append("dataset は辞書で指定してください")
    else:
        dataset = recipe["dataset"]
        if "name" not in dataset:
            problems.append("dataset.name が欠けています")
        elif not isinstance(dataset["name"], str):
            problems.append("dataset.name は文字列で指定してください")
        if "license" not in dataset:
            problems.append("dataset.license が欠けています")
        elif not isinstance(dataset["license"], str):
            problems.append("dataset.license は文字列で指定してください")

    # モデルは辞書で、base を文字列で持つ
    if "model" not in recipe:
        problems.append("model が欠けています")
    elif not isinstance(recipe["model"], dict):
        problems.append("model は辞書で指定してください")
    elif "base" not in recipe["model"]:
        problems.append("model.base が欠けています")
    elif not isinstance(recipe["model"]["base"], str):
        problems.append("model.base は文字列で指定してください")

    # 学習の手順数は 1 以上の整数（真偽値は整数として扱わない）
    if "steps" not in recipe:
        problems.append("steps が欠けています")
    else:
        steps = recipe["steps"]
        if isinstance(steps, bool) or not isinstance(steps, int):
            problems.append("steps は整数で指定してください")
        elif steps < 1:
            problems.append("steps は 1 以上で指定してください")

    return problems


# {"責務":"成果物のメタ情報とレシピの両方を検査し、合否と問題の一覧を一つの辞書にまとめる",
#  "処理":["両方が辞書かを確かめ、違えば ValueError にする","validate_artifact と validate_recipe の問題を順に連結する","問題が空なら ok を真にする"],
#  "引数":{"meta":"成果物のメタ情報の辞書","recipe":"課題・データ・レシピの辞書"},
#  "戻り値":"{\"ok\": 真偽値, \"problems\": 問題の文の list}",
#  "副作用":"なし",
#  "エラー":"meta または recipe が辞書でない時は ValueError（日本語）"}
def check_all(meta, recipe):
    # 上位の辞書の型が違う時は、検査の対象が無いので例外にする
    if not isinstance(meta, dict):
        raise ValueError("meta は辞書で指定してください")
    if not isinstance(recipe, dict):
        raise ValueError("recipe は辞書で指定してください")
    problems = validate_artifact(meta) + validate_recipe(recipe)
    return {"ok": len(problems) == 0, "problems": problems}
