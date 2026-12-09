# 判断 Task（Decision/Judgment）の入出力の検査と、判断ラベルの予測。
# 入力種別（text・image）と出力種別（text・label・image）を Task と Runtime の Capability で照らし、矛盾を拒否する。
# {"責務":{"judgment":"Task の入出力種別と Capability の矛盾を拒否し、判断ラベルを学習時のラベル集合から予測する"},
#  "処理":["Task の入出力種別が Capability に含まれるか確かめる","線形分類の成果物でラベルを予測する","ラベルが学習時のラベル集合に含まれることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"読むだけ"}}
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
    return linear_text.linear_evaluate(req)
