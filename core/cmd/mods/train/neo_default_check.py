# Neo の資源階層（tier）の既定の層配置が、層構成の検査（neo_composition_check）に通るかを確かめる純粋な関数。4 つの階層を順に検査する。ファイル I/O・ネットワークは使わない。標準ライブラリと同じフォルダの neo_tier_defaults・neo_composition_check のみ。
# 判断: 検査する階層は cpu_only・gpu_low・gpu_mid・gpu_high の 4 つを、この順で検査する
# 判断: 問題は「<階層名>: <問題>」の形で、見つかった順に全て入れる（途中で止めない）
# 判断: ok は問題が 1 件も無い時だけ True にする
# 判断: 検査の結果は現在の既定表をそのまま映す。既定表を直すかどうかは判断しない

from neo_composition_check import check_composition
from neo_tier_defaults import tier_defaults

CHECKED_TIERS = ("cpu_only", "gpu_low", "gpu_mid", "gpu_high")


# {"責務":{"check_defaults":"4 つの階層の既定の層配置を層構成の検査に通し、問題の一覧を返す"},
#  "処理":["CHECKED_TIERS の階層を順に取り出す","tier_defaults で既定の層配置（layers）を得る","check_composition で層構成を検査する","問題があれば「<階層名>: <問題>」の形で problems に追加する","問題が 1 件も無ければ ok を True にする"],
#  "引数":{},
#  "戻り値":{"ok":"問題が 1 件も無い時 True","problems":"「<階層名>: <問題>」の形の文字列の配列（見つかった順）"},
#  "副作用":"なし",
#  "エラー":{},
#  "補足":["現在の既定表では cpu_only の層配置 MW の最後が W のため、問題として報告される"]}
def check_defaults() -> dict:
    # 問題の一覧。階層を順に検査して追加する
    problems = []

    for tier in CHECKED_TIERS:
        # 階層の既定の層配置を取り出す
        layers = tier_defaults(tier)["layers"]

        # 層構成を検査し、問題があれば階層名を付けて集める
        composition = check_composition(layers)
        for problem in composition["problems"]:
            problems.append(tier + ": " + problem)

    return {"ok": len(problems) == 0, "problems": problems}
