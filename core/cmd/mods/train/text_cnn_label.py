# 判断 Task（text→label）を Text CNN で行う（U190）。学習・予測・評価は text_cnn.py に任せ、判断 Task の結びつきを足す。
# {"責務":{"module":"Text CNN の学習・予測・評価を判断 Task として包み、task.json の結びつきを必ず付ける"},
#  "処理":["判断 Task と Capability を照らす","text_cnn の学習を行い、出力先に task.json を置く","予測と評価の前に task.json の結びつきを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"学習は text_cnn の成果物と task.json を out_dir に書き、予測・評価は読むだけ"}}
import os

import judgment
import linear_text
import text_cnn

RUNTIME = "text-cnn-label"


# {"責務":{"text_cnn_label_train":"判断 Task（text→label）の Text CNN 版を学習する（op: text_cnn_label_train）"},
#  "処理":["判断 Task と text-cnn-label の Capability を照らす","データのラベルが 2 種類以上かを確かめる","text_cnn の学習を行い、task.json を置く"],
#  "引数":{"req":"text_cnn_train と同じ入力（dataset・out_dir・emb・filters・widths・epochs・lr・seed）"},
#  "戻り値":{"out_dir":"保存先","labels":"ラベルの数","train_accuracy":"学習データの正解率"},
#  "エラー":"Task の矛盾・データ・学習の誤りは ValueError"}
def text_cnn_label_train(req):
    judgment.check_task({"input": "text", "output": "label"}, RUNTIME)
    rows = linear_text.read_rows(req.get("dataset"))
    if len({lab for lab, _ in rows}) < 2:
        raise ValueError("判断のラベルは 2 種類以上にしてください")
    res = text_cnn.text_cnn_train(req)
    judgment.bind_task(res["out_dir"], RUNTIME)
    return res


# {"責務":{"_require_bound":"成果物に判断 Task の結びつき（task.json）があり、text-cnn-label として正しいかを確かめる"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{},"副作用":{"ファイル":"読むだけ"},
#  "エラー":"task.json が無い・結びつきが違う時は ValueError"}
def _require_bound(model_dir):
    if not isinstance(model_dir, str) or not os.path.exists(os.path.join(model_dir, judgment.TASK_FILE)):
        raise ValueError("判断 Task の成果物ではありません（task.json がありません）")
    judgment.check_bound_task(model_dir, RUNTIME)


# {"責務":{"text_cnn_label_predict":"文一つのラベルと確率を返す（op: text_cnn_label_predict）"},
#  "処理":["判断 Task と結びつきを確かめる","text_cnn の予測を行う"],
#  "引数":{"req":"model_dir と text"},"戻り値":{"label":"ラベル","probability":"確率"},
#  "エラー":"Task の矛盾・成果物・文の誤りは ValueError"}
def text_cnn_label_predict(req):
    judgment.check_task({"input": "text", "output": "label"}, RUNTIME)
    _require_bound(req.get("model_dir"))
    return text_cnn.text_cnn_predict(req)


# {"責務":{"text_cnn_label_evaluate":"ラベル付きの行で、判断の正解率を返す（op: text_cnn_label_evaluate）"},
#  "処理":["判断 Task と結びつきを確かめる","text_cnn の評価を行う"],
#  "引数":{"req":"model_dir と dataset（ラベル<TAB>文）"},"戻り値":{"accuracy":"正解率","rows":"行数"},
#  "エラー":"Task の矛盾・成果物・データの誤りは ValueError"}
def text_cnn_label_evaluate(req):
    judgment.check_task({"input": "text", "output": "label"}, RUNTIME)
    _require_bound(req.get("model_dir"))
    return text_cnn.text_cnn_evaluate(req)
