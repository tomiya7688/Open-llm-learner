# 計画の辞書（stages と layers）から、「段階 N 件・層 XXX」の一行の文字列を作る純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: stages はリスト必須（無い時は ValueError、リストでない時は TypeError）。件数は len(stages) をそのまま使う
# 判断: layers は str 必須。空白だけや改行を含む値は ValueError にする（一行を保つため）
# 判断: 仕様に無いキーは無視する

from __future__ import annotations


# {"責務":"計画の辞書を、段階の件数と層の並びを示す一行の文字列にする",
#  "処理":["plan が辞書か確かめる","stages が無い時は ValueError、リストでない時は TypeError にする","layers が無い時は ValueError、str でない時は TypeError にする","layers が空白だけか改行を含む時は ValueError にする","「段階 件数 件・層 layers」の形にまとめる"],
#  "引数":{"plan":"キー stages（list）と layers（str）を持つ辞書"},
#  "戻り値":{"line":"「段階 N 件・層 layers」の一行の str。N は stages の件数"},
#  "副作用":"なし（引数の plan は変えない）",
#  "エラー":{"TypeError":"plan が辞書でない時、stages がリストでない時、または layers が str でない時","ValueError":"stages や layers が無い時、layers が空白だけか改行を含む時"},
#  "補足":["stages が空のリストなら「段階 0 件」になる"]}
def plan_line(plan: dict) -> str:
    # 計画は辞書で受け取る
    if not isinstance(plan, dict):
        raise TypeError("plan は dict で指定してください")

    # 段階はリストで必ず与えられている必要がある
    if "stages" not in plan:
        raise ValueError("plan に stages がありません")
    stages = plan["stages"]
    if not isinstance(stages, list):
        raise TypeError("stages は list で指定してください")

    # 層の並びは一行の str でなければならない
    if "layers" not in plan:
        raise ValueError("plan に layers がありません")
    layers = plan["layers"]
    if not isinstance(layers, str):
        raise TypeError("layers は str で指定してください")
    if layers.strip() == "" or "\n" in layers or "\r" in layers:
        raise ValueError("layers は空でなく一行で指定してください")

    # 段階の件数と層を、所定の形の一行にまとめる
    return "段階 " + str(len(stages)) + " 件・層 " + layers
