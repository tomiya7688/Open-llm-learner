# 判断 Task（text→label）を SSM（ラベルごとの状態空間モデル）で行う（U192）。ラベルごとに SSM を学習し、文の負の対数尤度で振り分ける。
# {"責務":{"module":"ラベルごとに ssm の学習を行い、文を最も尤もらしいラベルに振り分ける（学習・予測・評価）"},
#  "処理":["ラベル<TAB>文 の行を読み、ラベルごとに文を行にして ssm_train を呼ぶ","予測では、各ラベルの SSM で文の負の対数尤度の和を求め、最も小さいラベルを返す","評価は正解率を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"学習は ssm_label.json・task.json と、ラベルごとの SSM の成果物を out_dir に書き、予測・評価は読むだけ"}}
import json
import math
import os

import torch
import torch.nn.functional as F

import judgment
import linear_text
import ssm

FORMAT = "open-llm-learner.ssm-label"
FORMAT_VERSION = "1"
FILE = "ssm_label.json"
RUNTIME = "ssm-label"


# {"責務":{"ssm_label_train":"判断 Task（text→label）の SSM 版を学習する（op: ssm_label_train）"},
#  "処理":["判断 Task と ssm-label の Capability を照らす","ラベルごとに文を行のファイルにし、ssm_train で学習する","ssm_label.json と task.json を書く"],
#  "引数":{"req":"dataset（ラベル<TAB>文）・out_dir・dim（ssm_train と同じ）・epochs・lr・seed"},
#  "戻り値":{"out_dir":"保存先","labels":"ラベルの数","examples":"行数"},
#  "エラー":"Task の矛盾・データ・学習の誤りは ValueError"}
def ssm_label_train(req):
    judgment.check_task({"input": "text", "output": "label"}, RUNTIME)
    rows = linear_text.read_rows(req.get("dataset"))
    labels = sorted({lab for lab, _ in rows})
    if len(labels) < 2:
        raise ValueError("判断のラベルは 2 種類以上にしてください")
    out = req.get("out_dir")
    if not isinstance(out, str) or not out:
        raise ValueError("out_dir を指定してください")
    os.makedirs(out, exist_ok=True)
    dirs = []
    for i, lab in enumerate(labels):
        sub = os.path.join(out, f"label_{i}")
        os.makedirs(sub, exist_ok=True)
        lines_path = os.path.join(sub, "lines.txt")
        with open(lines_path, "w", encoding="utf-8") as f:
            f.write("\n".join(t for lb, t in rows if lb == lab) + "\n")
        ssm.ssm_train(dict(req, dataset=lines_path, out_dir=sub))
        dirs.append(f"label_{i}")
    doc = {"format": FORMAT, "format_version": FORMAT_VERSION, "labels": labels, "dirs": dirs}
    with open(os.path.join(out, FILE), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, sort_keys=True)
    judgment.bind_task(out, RUNTIME)
    return {"out_dir": out, "labels": len(labels), "examples": len(rows)}


# {"責務":{"_load":"ssm_label.json を読み、ラベルと、ラベルごとの SSM（モデルと語彙）を返す"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{"labels":"ラベル","models":"ラベルごとの (モデル, 語彙)"},
#  "エラー":"形式・版が違う・ファイルが無い時は ValueError"}
def _load(model_dir):
    path = os.path.join(model_dir or "", FILE)
    if not os.path.exists(path):
        raise ValueError("ssm_label.json が見つかりません")
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    if doc.get("format") != FORMAT or doc.get("format_version") != FORMAT_VERSION:
        raise ValueError("ssm-label の成果物の形式・版が違います")
    models = [ssm.load_ssm(os.path.join(model_dir, d)) for d in doc["dirs"]]
    return list(doc["labels"]), models


# {"責務":{"_scores":"文を、各ラベルの SSM で負の対数尤度の和にする（小さいほど尤もらしい）。語彙に無い文字は一様分布の固定の費用とし、文脈からは外す"},
#  "処理":["文字を語彙の番号にし、語彙に無い文字は数えて文脈から外す","語彙に無い文字は log(語彙の数+1) の費用にする","残りの文字は SSM の次の文字の交差エントロピーを足す"],
#  "引数":{"models":"ラベルごとの (モデル, 語彙)","text":"文（2 文字以上）"},
#  "戻り値":{"scores":"ラベルごとの負の対数尤度の和"},"エラー":"文が 2 文字未満の時は ValueError"}
def _scores(models, text):
    if len(text) < 2:
        raise ValueError("入力の文は 2 文字以上にしてください")
    scores = []
    for model, chars in models:
        index = {ch: i for i, ch in enumerate(chars)}
        ids = [index[c] for c in text if c in index]
        unknown = len(text) - len(ids)
        total = unknown * math.log(len(chars) + 1)
        if len(ids) >= 2:
            logits = model(_tensor(ids[:-1]))[0]
            total += float(_ce_sum(logits, ids[1:]))
        scores.append(total)
    return scores


# {"責務":{"_tensor":"番号のリストを、モデルに渡す LongTensor にする"},"引数":{"ids":"文字の番号のリスト"},"戻り値":"torch.Tensor"}
def _tensor(ids):
    return torch.tensor([ids], dtype=torch.long)


# {"責務":{"_ce_sum":"次の文字の予測の交差エントロピーの和を返す"},"引数":{"logits":"予測の値","truth":"正解の番号のリスト"},"戻り値":"和（float）"}
def _ce_sum(logits, truth):
    with torch.no_grad():
        return F.cross_entropy(logits, torch.tensor(truth, dtype=torch.long), reduction="sum")


# {"責務":{"ssm_label_predict":"文一つのラベルと確率を返す（op: ssm_label_predict）"},
#  "処理":["判断 Task と結びつきを確かめる","各ラベルの SSM で負の対数尤度の和を求め、最も小さいラベルを選ぶ","確率はその負の値のソフトマックス"],
#  "引数":{"req":"model_dir と text（2 文字以上）"},"戻り値":{"label":"ラベル","probability":"確率"},
#  "エラー":"Task の矛盾・成果物・文の誤りは ValueError"}
def ssm_label_predict(req):
    judgment.check_task({"input": "text", "output": "label"}, RUNTIME)
    model_dir = req.get("model_dir")
    judgment.check_bound_task(model_dir, RUNTIME)
    labels, models = _load(model_dir)
    text = req.get("text")
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")
    sc = _scores(models, text)
    best = min(range(len(labels)), key=lambda i: (sc[i], i))
    # 対数尤度 s = -sc のソフトマックス（最大を引いて数値を安定させる）
    s = [-v for v in sc]
    m = max(s)
    z = sum(math.exp(v - m) for v in s)
    return {"label": labels[best], "probability": math.exp(s[best] - m) / z}


# {"責務":{"ssm_label_evaluate":"ラベル付きの行で、予測の正解率を返す（op: ssm_label_evaluate）"},
#  "処理":["判断 Task と結びつきを確かめる","行ごとに予測し、正解の数を数える"],
#  "引数":{"req":"model_dir と dataset（ラベル<TAB>文）"},"戻り値":{"accuracy":"正解率","rows":"行数"},
#  "エラー":"Task の矛盾・成果物・データの誤りは ValueError"}
def ssm_label_evaluate(req):
    judgment.check_task({"input": "text", "output": "label"}, RUNTIME)
    model_dir = req.get("model_dir")
    judgment.check_bound_task(model_dir, RUNTIME)
    labels, models = _load(model_dir)
    rows = linear_text.read_rows(req.get("dataset"))
    correct = 0
    for lab, text in rows:
        sc = _scores(models, text)
        pred = min(range(len(labels)), key=lambda i: (sc[i], i))
        correct += int(labels[pred] == lab)
    return {"accuracy": correct / len(rows), "rows": len(rows)}
