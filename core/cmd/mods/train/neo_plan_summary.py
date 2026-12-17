# Neo の計画の辞書から、段階数と層の文字数の要約を作る純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: stages が無い、またはリストでない時は ValueError にする（仕様どおり）
# 判断: layers が無い時は ValueError にし、layers が str でない時は TypeError にする
# 判断: layers が空の文字列の時は、層の文字数を 0 として受ける


# {"責務":{"summarize_plan":"計画の辞書から、段階数と層の文字数を入れた要約の dict を作る"},
#  "処理":["plan が dict か確かめ、違えば TypeError にする","stages が無い、またはリストでなければ ValueError にする","layers が無ければ ValueError にする","layers が str か確かめ、違えば TypeError にする","stage_count に len(stages)、layer_count に len(layers) を入れて返す"],
#  "引数":{"plan":"計画の辞書。stages（list）と layers（str）を持つ"},
#  "戻り値":{"summary":"{\"stage_count\": 段階数, \"layer_count\": 層の文字数} の dict"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"plan が dict でない、または layers が str でない時","ValueError":"stages が無い・リストでない時、または layers が無い時"},
#  "補足":["layer_count は空白を含む文字数をそのまま数える"]}
def summarize_plan(plan: dict) -> dict:
    # 計画は dict でなければならない
    if not isinstance(plan, dict):
        raise TypeError("plan は dict で指定してください")

    # 段階は list で必須
    if "stages" not in plan:
        raise ValueError("plan に stages がありません")
    stages = plan["stages"]
    if not isinstance(stages, list):
        raise ValueError("stages は list で指定してください")

    # 層の並びは str で必須
    if "layers" not in plan:
        raise ValueError("plan に layers がありません")
    layers = plan["layers"]
    if not isinstance(layers, str):
        raise TypeError("layers は文字列で指定してください")

    return {"stage_count": len(stages), "layer_count": len(layers)}
