# 釉薬の調合（U4718）。釉薬の割合と作る量から各材料の重さを求める純粋関数のモジュール。
# 外部への通信・ファイル書き込み・GPU は使わない。
# 判断（設計書に無い値）: 割合は相対値（合計で割る）として扱い、百分率である必要は無い。
#   材料の重さは 0.1 グラム単位に丸める。材料名は空でない文字列、割合は 0 より大きい有限の数値に限る。
# {"責務":{"module":"釉薬の割合と作る量から、材料ごとの重さを割合どおりに求める"},
#  "処理":["_check_ratio_table: 割合の表が空でなく、材料名と割合が正しいかを確かめる","glaze_amounts: 作る量を割合の合計で配分し、0.1 グラム単位に丸める"],
#  "補足":"割合の合計は 1 でなくてもよい。配分は割合の比で決まる。"}
import math


# {"責務":{"_check_ratio_table":"釉薬の割合の表を確かめ、材料名・割合・作る量の不正を拒否する"},
#  "処理":["表が辞書で空でないか確かめる","材料名が空でない文字列か、割合が 0 より大きい有限の数値かを確かめる","作る量が 0 より大きい有限の数値かを確かめる"],
#  "引数":{"ratios":"材料名から割合への辞書","batch_g":"作る量（グラム）"},
#  "戻り値":{"なし":"値が正しければ何もしない"},
#  "エラー":"表が空、材料名や割合や作る量が不正な時は ValueError"}
def _check_ratio_table(ratios, batch_g):
    if not isinstance(ratios, dict) or len(ratios) == 0:
        raise ValueError("釉薬の割合は空でない辞書で指定してください")
    for name, part in ratios.items():
        if not isinstance(name, str) or name == "":
            raise ValueError("材料名は空でない文字列で指定してください")
        if isinstance(part, bool) or not isinstance(part, (int, float)):
            raise ValueError("割合は数値で指定してください")
        if not math.isfinite(part) or part <= 0:
            raise ValueError("割合は 0 より大きい値にしてください")
    if isinstance(batch_g, bool) or not isinstance(batch_g, (int, float)):
        raise ValueError("作る量は数値で指定してください")
    if not math.isfinite(batch_g) or batch_g <= 0:
        raise ValueError("作る量は 0 より大きい値にしてください")


# {"責務":{"glaze_amounts":"釉薬の割合と作る量から、材料ごとの重さを割合どおりに求める"},
#  "処理":["割合の表と作る量を確かめる","割合の合計を求める","各材料に作る量 × 割合 ÷ 合計 を当てる","0.1 グラム単位に丸める"],
#  "引数":{"ratios":"材料名から割合への辞書（例: {\"長石\": 50, \"石灰石\": 30}）","batch_g":"作る量（グラム）"},
#  "戻り値":{"材料の重さ":"材料名から重さ（グラム、小数第一位まで）への辞書"},
#  "エラー":"割合の表や作る量が不正な時は ValueError"}
def glaze_amounts(ratios, batch_g):
    _check_ratio_table(ratios, batch_g)

    # 割合の合計で割って配分するので、割合が相対値でも同じ結果になる
    total_part = sum(ratios.values())
    amounts = {}
    for name, part in ratios.items():
        amounts[name] = round(batch_g * part / total_part, 1)
    return amounts
