"""Issue #157 (TSN) の小さな参照実装。

標準ライブラリのみを使う純粋関数で構成する。実験や学習は行わない。
"""

import math


# {"責務":"複数の実行結果を比較し、最良の名前と順位を返す","処理":["入力の型と値を検証する","スコアの降順に並べ、同点は名前の昇順で並べる","先頭を最良として返す"],"引数":{"runs":"name(str)とscore(有限のfloat)を持つ辞書のリスト"},"戻り値":"best と ranking を持つ辞書","エラー":"空のリスト、または不正な要素の場合は ValueError"}
def compare_runs(runs):
    # 入力が空でないリストであることを確認する
    if not isinstance(runs, list) or len(runs) == 0:
        raise ValueError("runs は空でないリストで指定してください")
    # 各要素の name と score を検証する
    for item in runs:
        if not isinstance(item, dict):
            raise ValueError("runs の要素は辞書で指定してください")
        name = item.get("name")
        score = item.get("score")
        if not isinstance(name, str):
            raise ValueError("name は文字列で指定してください")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValueError("score は数値で指定してください")
        if not math.isfinite(float(score)):
            raise ValueError("score は有限の値で指定してください")
    # スコアの降順、同点は名前の昇順で並べる
    ordered = sorted(runs, key=lambda r: (-float(r["score"]), r["name"]))
    ranking = [r["name"] for r in ordered]
    return {"best": ranking[0], "ranking": ranking}


# {"責務":"ベースラインから候補への精度の改善量を求める","処理":["両方の値が [0,1] の範囲かを検証する","候補から基準を引く","小数点以下4桁に丸める"],"引数":{"baseline":"基準の精度(0以上1以下)","candidate":"候補の精度(0以上1以下)"},"戻り値":"改善量(小数点以下4桁に丸めたfloat)","エラー":"範囲外や数値でない場合は ValueError"}
def accuracy_gain(baseline, candidate):
    # 両方の引数を [0,1] の数値として検証する
    for label, value in (("baseline", baseline), ("candidate", candidate)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{label} は数値で指定してください")
        if not math.isfinite(float(value)) or not (0.0 <= float(value) <= 1.0):
            raise ValueError(f"{label} は 0 以上 1 以下で指定してください")
    return round(float(candidate) - float(baseline), 4)


# {"責務":"改善量あたりの計算時間を求める","処理":["改善量が正かを判定する","正なら秒数を改善量で割る","正でなければ None を返す"],"引数":{"gain":"精度の改善量(float)","seconds":"計算時間の秒数(0以上の有限値)"},"戻り値":"改善量1あたりの秒数(float)、改善量が0以下なら None","エラー":"seconds が負や有限でない場合、または数値でない場合は ValueError"}
def cost_per_gain(gain, seconds):
    # seconds が 0 以上の有限の数値かを検証する
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise ValueError("seconds は数値で指定してください")
    if not math.isfinite(float(seconds)) or float(seconds) < 0:
        raise ValueError("seconds は 0 以上の有限の値で指定してください")
    # 改善量が正のときだけ割り算する
    if gain <= 0:
        return None
    return float(seconds) / float(gain)


# {"責務":"パラメータ予算を層の数で均等に分割する参照計画を作る","処理":["予算と層数が整数で条件を満たすかを検証する","予算を層数で割った商を層あたりの数とする","層あたり数に層数を掛けて合計を求める"],"引数":{"params_budget":"パラメータの総予算(整数、層数以上)","layers":"層の数(1以上の整数)"},"戻り値":"per_layer と total を持つ辞書","エラー":"条件を満たさない場合は ValueError"}
def plan_small_ref(params_budget, layers):
    # 整数であることと、予算が層数以上であることを検証する
    if isinstance(params_budget, bool) or not isinstance(params_budget, int):
        raise ValueError("params_budget は整数で指定してください")
    if isinstance(layers, bool) or not isinstance(layers, int):
        raise ValueError("layers は整数で指定してください")
    if layers < 1:
        raise ValueError("layers は 1 以上で指定してください")
    if params_budget < layers:
        raise ValueError("params_budget は layers 以上で指定してください")
    # 予算を層数で均等に割る（端数は切り捨て）
    per_layer = params_budget // layers
    return {"per_layer": per_layer, "total": per_layer * layers}
