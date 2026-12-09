# 判断 Task（Decision/Judgment）の入出力の検査と、判断ラベルの予測。
# 入力種別（text・image）と出力種別（text・label・image）を Task と Runtime の Capability で照らし、矛盾を拒否する。
# {"責務":{"judgment":"Task の入出力種別と Capability の矛盾を拒否し、判断ラベルを学習時のラベル集合から予測する"},
#  "処理":["Task の入出力種別が Capability に含まれるか確かめる","線形分類の成果物でラベルを予測する","ラベルが学習時のラベル集合に含まれることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"読むだけ"}}
import json
import os

import linear_text

INPUT_KINDS = ("text", "image")
OUTPUT_KINDS = ("text", "label", "image")

# 既知の Runtime の Capability（入力種別・出力種別）。新しい Runtime はここに足す。
# {"責務":{"RUNTIMES":"Runtime 名から、対応する入力種別と出力種別の集合を引けるようにする"}}
RUNTIMES = {
    "linear-text": {"input": {"text"}, "output": {"label"}},
    "native": {"input": {"text"}, "output": {"text"}},
    "strata": {"input": {"text"}, "output": {"text"}},
    "image-gen": {"input": {"text"}, "output": {"image"}},
    "image-label": {"input": {"image"}, "output": {"label"}},  # 画像分類（image_label.py）
    "ngram-label": {"input": {"text"}, "output": {"label"}},  # N-gram による判断（ngram_label.py）
    "text-cnn-label": {"input": {"text"}, "output": {"label"}},  # Text CNN による判断（text_cnn_label.py）
    "hybrid-label": {"input": {"text"}, "output": {"label"}},  # Hybrid による判断（hybrid_label.py）
    "ssm-label": {"input": {"text"}, "output": {"label"}},  # SSM による判断（ssm_label.py）
}


# {"責務":{"check_task":"Task の入出力種別が Runtime の Capability に含まれるかを確かめる"},
#  "処理":["入力・出力の種別が既知かを確かめる","Runtime の Capability を引く","どちらかが含まれなければ ValueError にする"],
#  "引数":{"task":"{input, output} の辞書","runtime":"Runtime 名"},
#  "戻り値":{"ok":"矛盾が無ければ真"},
#  "エラー":"種別が未知・Runtime が未知・Capability に無い時は ValueError"}
def check_task(task, runtime):
    if not isinstance(task, dict):
        raise ValueError("task は {input, output} の辞書で指定してください")
    inp, out = task.get("input"), task.get("output")
    if inp not in INPUT_KINDS or out not in OUTPUT_KINDS:
        raise ValueError("input は text・image、output は text・label のどれかにしてください")
    if runtime not in RUNTIMES:
        raise ValueError(f"未知の Runtime です: {runtime}")
    cap = RUNTIMES[runtime]
    if inp not in cap["input"]:
        raise ValueError(f"Runtime {runtime} は入力種別 {inp} を扱えません")
    if out not in cap["output"]:
        raise ValueError(f"Runtime {runtime} は出力種別 {out} を返せません")
    return True


# {"責務":{"judgment_predict":"判断ラベルを予測する。Task と Runtime の矛盾を先に拒否し、ラベルが学習時の集合にあることを確かめる"},
#  "処理":["linear-text の Capability と判断 Task を照らす","線形分類の成果物でラベルを予測する","ラベルが linear.json の labels に含まれるか確かめる"],
#  "引数":{"req":"model_dir と text"},
#  "戻り値":{"label":"予測したラベル","probability":"その確率"},
#  "エラー":"Task の矛盾・学習時の集合に無いラベル・入力の誤りは ValueError"}
def judgment_predict(req):
    check_task({"input": "text", "output": "label"}, "linear-text")
    check_bound_task(req.get("model_dir"))
    res = linear_text.linear_predict(req)
    labels = linear_text.load(req.get("model_dir"))[0]
    if res["label"] not in labels:
        raise ValueError("予測したラベルが学習時のラベル集合にありません")
    return res


# {"責務":{"judgment_evaluate":"ラベル付きデータで判断の正解率を返す。Task と Runtime の矛盾を先に拒否する"},
#  "処理":["linear-text の Capability と判断 Task を照らす","線形分類の評価を行う（ラベル<TAB>文）"],
#  "引数":{"req":"model_dir と dataset（linear_evaluate と同じ）"},
#  "戻り値":{"accuracy":"正解率","rows":"評価した行数"},
#  "エラー":"Task の矛盾・データや成果物の誤りは ValueError"}
def judgment_evaluate(req):
    check_task({"input": "text", "output": "label"}, "linear-text")
    check_bound_task(req.get("model_dir"))
    return linear_text.linear_evaluate(req)


TASK_FILE = "task.json"  # 成果物が結ばれた判断 Task を書く（学習の成果物に置く）
TASK_FORMAT = "open-llm-learner.judgment-task"
TASK_FORMAT_VERSION = "1"


# {"責務":{"bind_task":"学習した成果物に、判断 Task（text→label・linear-text）との結びつきを task.json として書く"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{},"副作用":{"ファイル":"model_dir/task.json を書く"},
#  "エラー":"書き込みに失敗したら OSError"}
def bind_task(model_dir, runtime="linear-text", input_kind="text"):
    doc = {"format": TASK_FORMAT, "format_version": TASK_FORMAT_VERSION,
           "input": input_kind, "output": "label", "runtime": runtime}
    with open(os.path.join(model_dir, TASK_FILE), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)


# {"責務":{"check_bound_task":"成果物に task.json があれば、判断 Task との結びつきが正しいかを確かめる（無ければ従来の成果物として通す）"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{},"副作用":{"ファイル":"読むだけ"},
#  "エラー":"形式・版・結びつきが違う時は ValueError"}
def check_bound_task(model_dir, runtime="linear-text", input_kind="text"):
    path = os.path.join(model_dir, TASK_FILE)
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    if doc.get("format") != TASK_FORMAT or doc.get("format_version") != TASK_FORMAT_VERSION:
        raise ValueError("判断 Task の結びつきの形式・版が違います")
    if (doc.get("input"), doc.get("output"), doc.get("runtime")) != (input_kind, "label", runtime):
        raise ValueError(f"成果物は判断 Task（{input_kind}→label・{runtime}）に結ばれていません")


# {"責務":{"judgment_train":"判断 Task（text→label）の学習: Task と Runtime を検査してから線形分類で学習し、task.json を置く（op: judgment_train）"},
#  "処理":["判断 Task と linear-text の Capability を照らす","線形分類の学習を行う","成果物に判断 Task の結びつきを書く"],
#  "引数":{"req":"linear_train と同じ入力（dataset・out_dir など）"},
#  "戻り値":{"result":"linear_train の結果（task を含む）"},
#  "エラー":"Task の矛盾・学習の誤りは ValueError"}
def judgment_train(req):
    check_task({"input": "text", "output": "label"}, "linear-text")
    res = linear_text.linear_train(req)
    bind_task(res["out_dir"])
    res["task"] = {"input": "text", "output": "label", "runtime": "linear-text"}
    return res


# {"責務":{"report_from":"（真のラベル, 予測のラベル）の並びから、正解率・ラベル別の指標・混同行列を組む"},
#  "処理":["混同行列を数える","ラベルごとの適合率・再現率・F1・件数を出す","正解率を返す"],
#  "引数":{"pairs":"（真, 予測）の並び"},"戻り値":{"accuracy":"正解率","rows":"件数","labels":"ラベル別の指標","confusion":"[正解][予測] の件数"},
#  "エラー":"空の並びは ValueError"}
def report_from(pairs):
    if not pairs:
        raise ValueError("評価する行がありません")
    confusion = {}
    for truth, pred in pairs:
        confusion.setdefault(truth, {}).setdefault(pred, 0)
        confusion[truth][pred] += 1
    per = {}
    for lab in sorted(set(confusion) | {p for row in confusion.values() for p in row}):
        tp = confusion.get(lab, {}).get(lab, 0)
        support = sum(confusion.get(lab, {}).values())
        predicted = sum(row.get(lab, 0) for row in confusion.values())
        precision = tp / predicted if predicted else 0.0
        recall = tp / support if support else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per[lab] = {"precision": precision, "recall": recall, "f1": f1, "support": support}
    correct = sum(confusion.get(t, {}).get(t, 0) for t in confusion)
    return {"accuracy": correct / len(pairs), "rows": len(pairs), "labels": per, "confusion": confusion}


# {"責務":{"judgment_report":"ラベル付きデータで判断の詳細を返す: 正解率・ラベル別の適合率・再現率・F1・混同行列（op: judgment_report）"},
#  "処理":["Task と linear-text の Capability を照らし、結びつきを確かめる","各行を予測し、report_from で指標を組む"],
#  "引数":{"req":"model_dir と dataset（ラベル<TAB>文）"},
#  "戻り値":{"accuracy":"正解率","rows":"行数","labels":"ラベルごとの指標","confusion":"混同行列"},
#  "エラー":"Task の矛盾・データや成果物の誤りは ValueError"}
def judgment_report(req):
    check_task({"input": "text", "output": "label"}, "linear-text")
    check_bound_task(req.get("model_dir"))
    model = linear_text.load(req.get("model_dir"))
    rows = linear_text.read_rows(req.get("dataset"))
    return report_from([(truth, linear_text.predict_one(model, text)[0]) for truth, text in rows])


# {"責務":{"judgment_image_train":"画像の判断 Task（image→label・image-label）の学習: Task と Runtime を検査してから画像分類で学習し、task.json を置く（op: judgment_image_train）"},
#  "処理":["判断 Task と image-label の Capability を照らす","画像分類の学習を行う","成果物に画像の判断 Task の結びつきを書く"],
#  "引数":{"req":"image_label_train と同じ入力（dataset・out_dir など）"},
#  "戻り値":{"result":"image_label_train の結果（task を含む）"},
#  "エラー":"Task の矛盾・学習の誤りは ValueError"}
def judgment_image_train(req):
    import image_label
    check_task({"input": "image", "output": "label"}, "image-label")
    res = image_label.image_label_train(req)
    bind_task(res["out_dir"], runtime="image-label", input_kind="image")
    res["task"] = {"input": "image", "output": "label", "runtime": "image-label"}
    return res


# {"責務":{"judgment_image_predict":"画像の判断ラベルを予測する。Task と Runtime の矛盾を先に拒否し、ラベルが学習時の集合にあることを確かめる（op: judgment_image_predict）"},
#  "処理":["image-label の Capability と画像の判断 Task を照らす","成果物の結びつきを確かめる","画像分類の予測を行い、学習時のラベル集合を確かめる"],
#  "引数":{"req":"model_dir と pixels（image_label_predict と同じ）"},
#  "戻り値":{"label":"予測したラベル","probability":"その確率"},
#  "エラー":"Task の矛盾・学習時の集合に無いラベル・入力の誤りは ValueError"}
def judgment_image_predict(req):
    import image_label
    check_task({"input": "image", "output": "label"}, "image-label")
    check_bound_task(req.get("model_dir"), runtime="image-label", input_kind="image")
    res = image_label.image_label_predict(req)
    labels = image_label._load(req.get("model_dir"))[0]
    if res["label"] not in labels:
        raise ValueError("予測したラベルが学習時のラベル集合にありません")
    return res


# {"責務":{"judgment_image_evaluate":"画像とラベルの組で判断の正解率を返す。Task と Runtime の矛盾を先に拒否する（op: judgment_image_evaluate）"},
#  "処理":["image-label の Capability と画像の判断 Task を照らす","成果物の結びつきを確かめる","画像分類の評価を行う"],
#  "引数":{"req":"model_dir と dataset（image_label_evaluate と同じ）"},
#  "戻り値":{"accuracy":"正解率","rows":"評価した行数"},
#  "エラー":"Task の矛盾・データや成果物の誤りは ValueError"}
def judgment_image_evaluate(req):
    import image_label
    check_task({"input": "image", "output": "label"}, "image-label")
    check_bound_task(req.get("model_dir"), runtime="image-label", input_kind="image")
    return image_label.image_label_evaluate(req)


# {"責務":{"judgment_image_report":"画像の判断の評価を、正解・予測の表（正解率・ラベル別の指標・混同行列）で返す。Task と結びつきを先に確かめる（op: judgment_image_report）"},
#  "処理":["image-label の Capability と画像の判断 Task を照らす","成果物の結びつきを確かめる","画像分類の予測と正解の組を作り、report_from で表にする"],
#  "引数":{"req":"model_dir と dataset（image_label_report と同じ）"},
#  "戻り値":{"accuracy":"正解率","rows":"件数","labels":"ラベル別の指標","confusion":"混同行列"},
#  "エラー":"Task の矛盾・データや成果物の誤りは ValueError"}
def judgment_image_report(req):
    import image_label
    check_task({"input": "image", "output": "label"}, "image-label")
    check_bound_task(req.get("model_dir"), runtime="image-label", input_kind="image")
    return image_label.image_label_report(req)

