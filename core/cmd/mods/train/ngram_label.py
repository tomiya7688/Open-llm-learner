# 判断 Task（text→label）を N-gram（ラベルごとの言語モデル）で行う（U189）。
# {"責務":{"module":"ラベルごとに N-gram の表を学習し、文を最も尤もらしいラベルに振り分ける（学習・予測・評価）"},
#  "処理":["ラベル<TAB>文 の行を読み、ラベルごとに文を連ねて N-gram の表を作る","予測では、各ラベルの表で文の負の対数尤度を求め、最も小さいラベルを返す","評価では正解率を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"学習は ngram_label.json と task.json を out_dir に書き、予測・評価は読むだけ"}}
import json
import math
import os

import judgment
import linear_text
import ngram

FORMAT = "open-llm-learner.ngram-label"
FORMAT_VERSION = "1"
FILE = "ngram_label.json"
RUNTIME = "ngram-label"
MAX_ORDER = 8


# {"責務":{"_int_field":"整数の入力を読む。null・配列・辞書・真偽値は型違いとして InputError にする（U372）"},
#  "引数":{"req":"入力（辞書）","key":"読む項目の名前","default":"項目が無い時の既定値"},
#  "戻り値":{"value":"整数（int）"},"エラー":{"InputError":"型が整数でない時"},"副作用":{}}
def _int_field(req, key, default):
    value = req.get(key, default)
    if value is None or isinstance(value, (bool, list, dict)):
        import trainer  # 循環 import を避けるため、使う時だけ読む
        trainer.fail(f"{key} は整数にしてください")
    return int(value)


# {"責務":{"ngram_label_train":"判断 Task（text→label）の N-gram 版を学習する（op: ngram_label_train）"},
#  "処理":["判断 Task と ngram-label の Capability を照らす","ラベルごとに文を連ねて N-gram の表を作る","ngram_label.json と task.json を書く"],
#  "引数":{"req":"dataset（ラベル<TAB>文）・out_dir・order（2〜8、既定 3）・k（既定 0.1）"},
#  "戻り値":{"out_dir":"保存先","labels":"ラベルの数","examples":"行数"},
#  "エラー":"Task の矛盾・データ・order や k の誤りは ValueError"}
def ngram_label_train(req):
    judgment.check_task({"input": "text", "output": "label"}, RUNTIME)
    order = _int_field(req, "order", 3)
    k = float(req.get("k", 0.1))
    # 無限大（inf）と NaN を除き、正の有限な値だけ許す
    if not (2 <= order <= MAX_ORDER) or not (math.isfinite(k) and k > 0):
        raise ValueError(f"order は 2〜{MAX_ORDER}、k は正の数にしてください")
    rows = linear_text.read_rows(req.get("dataset"))
    labels = sorted({lab for lab, _ in rows})
    if len(labels) < 2:
        raise ValueError("判断のラベルは 2 種類以上にしてください")
    tables = {}
    for lab in labels:
        text = "\n".join(t for lb, t in rows if lb == lab).encode("utf-8")
        tables[lab] = _dump(ngram.train_counts(list(text), order))
    out = req.get("out_dir")
    if not isinstance(out, str) or not out:
        raise ValueError("out_dir を指定してください")
    os.makedirs(out, exist_ok=True)
    doc = {"format": FORMAT, "format_version": FORMAT_VERSION, "order": order, "k": k, "labels": labels,
           "tables": tables}
    with open(os.path.join(out, FILE), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, sort_keys=True)
    judgment.bind_task(out, RUNTIME)
    return {"out_dir": out, "labels": len(labels), "examples": len(rows), "order": order}


# {"責務":{"_dump":"N-gram の表（文脈の tuple → 次の値の数）を、JSON に書ける形（文脈の並びと次の値の対）にする"},
#  "引数":{"table":"train_counts の結果"},"戻り値":{"rows":"[文脈の並び, {次の値: 数}] の並び"},"副作用":{}}
def _dump(table):
    return [[list(ctx), {str(n): c for n, c in row.items()}] for ctx, row in table.items()]


# {"責務":{"_restore":"JSON の表を、文脈の tuple と次の値の整数の表に戻す"},
#  "引数":{"rows":"_dump の結果"},"戻り値":{"table":"train_counts と同じ形の表"},"副作用":{}}
def _restore(rows):
    return {tuple(ctx): {int(n): c for n, c in row.items()} for ctx, row in rows}


# {"責務":{"_load":"ngram_label.json を読み、順序・加算の値・ラベルと表を返す"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{"order":"窓の長さ","k":"加算の値","labels":"ラベル","tables":"ラベルごとの表"},
#  "エラー":"形式・版が違う・ファイルが無い時は ValueError"}
def _load(model_dir):
    path = os.path.join(model_dir or "", FILE)
    if not os.path.exists(path):
        raise ValueError("ngram_label.json が見つかりません")
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    if doc.get("format") != FORMAT or doc.get("format_version") != FORMAT_VERSION:
        raise ValueError("ngram-label の成果物の形式・版が違います")
    tables = {lab: _restore(rows) for lab, rows in doc["tables"].items()}
    return int(doc["order"]), float(doc["k"]), list(doc["labels"]), tables


# {"責務":{"_scores":"文を、各ラベルの表で負の対数尤度の和にする（小さいほど尤もらしい）"},
#  "引数":{"tables":"ラベルごとの表","order":"窓の長さ","k":"加算の値","text":"文"},
#  "戻り値":{"scores":"ラベルごとの負の対数尤度の和"},"エラー":"文が order より短い時は ValueError"}
def _scores(labels, tables, order, k, text):
    data = list(text.encode("utf-8"))
    if len(data) <= order - 1:
        raise ValueError("入力の文が order より短すぎます")
    n = len(data) - order + 1
    return {lab: ngram.evaluate_nll(tables[lab], data, order, k) * n for lab in labels}


# {"責務":{"ngram_label_predict":"文一つのラベルと確率を返す（op: ngram_label_predict）"},
#  "処理":["判断 Task と結びつきを確かめる","各ラベルの表で負の対数尤度の和を求め、最も小さいラベルを選ぶ","確率はその負の値のソフトマックス"],
#  "引数":{"req":"model_dir と text"},"戻り値":{"label":"ラベル","probability":"確率"},
#  "エラー":"Task の矛盾・成果物・文の誤りは ValueError"}
def ngram_label_predict(req):
    judgment.check_task({"input": "text", "output": "label"}, RUNTIME)
    model_dir = req.get("model_dir")
    judgment.check_bound_task(model_dir, RUNTIME)
    order, k, labels, tables = _load(model_dir)
    text = req.get("text")
    if not isinstance(text, str) or not text:
        raise ValueError("text は空でない文字列にしてください")
    sc = _scores(labels, tables, order, k, text)
    best = min(labels, key=lambda lab: (sc[lab], labels.index(lab)))
    # 対数尤度 s = -sc のソフトマックス（最大を引いて数値を安定させる）
    s = {lab: -sc[lab] for lab in labels}
    m = max(s.values())
    z = sum(math.exp(s[lab] - m) for lab in labels)
    return {"label": best, "probability": math.exp(s[best] - m) / z}


# {"責務":{"ngram_label_evaluate":"ラベル付きの行で、予測の正解率を返す（op: ngram_label_evaluate）"},
#  "引数":{"req":"model_dir と dataset（ラベル<TAB>文）"},"戻り値":{"accuracy":"正解率","rows":"行数"},
#  "エラー":"Task の矛盾・成果物・データの誤りは ValueError"}
def ngram_label_evaluate(req):
    judgment.check_task({"input": "text", "output": "label"}, RUNTIME)
    model_dir = req.get("model_dir")
    judgment.check_bound_task(model_dir, RUNTIME)
    order, k, labels, tables = _load(model_dir)
    rows = linear_text.read_rows(req.get("dataset"))
    correct = 0
    for lab, text in rows:
        sc = _scores(labels, tables, order, k, text)
        pred = min(labels, key=lambda x: (sc[x], labels.index(x)))
        correct += int(pred == lab)
    return {"accuracy": correct / len(rows), "rows": len(rows)}
