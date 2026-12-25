"""Issue #152（能力の分離と統合）の配信 op を OPS に並べるモジュールです。

各 op は issue152_capability の関数を呼び、params（dict）から必要な値を取り出します。
学習の状態やファイルには触れません。
"""

import issue152_capability

# {"責務":{"_require_dict":"params が dict であることを確かめる"},
#  "処理":["dict でなければ TypeError を送出する"],
#  "引数":{"params":"op に渡された引数"},
#  "戻り値":"なし（不正なら例外）",
#  "副作用":"なし",
#  "エラー":"dict でない場合は TypeError（日本語）"}
def _require_dict(params):
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")


# {"責務":{"_require_keys":"params に必要なキーがすべてあることを確かめる"},
#  "処理":["不足しているキーを集める","不足があれば ValueError を送出する"],
#  "引数":{"params":"検査する dict","keys":"必要なキーの名前のタプル"},
#  "戻り値":"なし（不足があれば例外）",
#  "副作用":"なし",
#  "エラー":"キーが不足している場合は ValueError（日本語）"}
def _require_keys(params, keys):
    missing = [key for key in keys if key not in params]
    if missing:
        raise ValueError("必要なキーがありません: " + ", ".join(missing))


# {"責務":{"run_combine_scores":"複数の採点を重み付き平均し、最高の能力を添えて返す"},
#  "処理":["params が dict かを確かめる","parts と weights の存在を確かめる","combine_scores で合成する","best_ability_head で最高の能力を求める"],
#  "引数":{"params":"{\"parts\": 採点 dict のリスト, \"weights\": 正の数のリスト}"},
#  "戻り値":"{\"scores\": 合成した採点, \"best\": 最高の能力名}",
#  "副作用":"なし",
#  "エラー":"params が dict でない場合は TypeError、キー不足や不正値は ValueError（日本語）"}
def run_combine_scores(params):
    _require_dict(params)
    _require_keys(params, ("parts", "weights"))
    scores = issue152_capability.combine_scores(params["parts"], params["weights"])
    best = issue152_capability.best_ability_head(scores)
    return {"scores": scores, "best": best}


# {"責務":{"run_gap_report":"目標に対する不足を報告し、すべて満たしているかを添えて返す"},
#  "処理":["params が dict かを確かめる","scores と target の存在を確かめる","gap_report で不足を求める","integrate_ok で全体の判定を求める"],
#  "引数":{"params":"{\"scores\": 能力名から得点への dict, \"target\": 能力名から目標値への dict}"},
#  "戻り値":"{\"gaps\": 不足の dict, \"ok\": 全目標を満たすかの真偽値}",
#  "副作用":"なし",
#  "エラー":"params が dict でない場合は TypeError、キー不足や不正値は ValueError（日本語）"}
def run_gap_report(params):
    _require_dict(params)
    _require_keys(params, ("scores", "target"))
    gaps = issue152_capability.gap_report(params["scores"], params["target"])
    ok = issue152_capability.integrate_ok(params["scores"], params["target"])
    return {"gaps": gaps, "ok": ok}


# 配信 op の名前から実行関数への対応表
OPS = {
    "utility_combine_scores": run_combine_scores,
    "utility_gap_report": run_gap_report,
}
