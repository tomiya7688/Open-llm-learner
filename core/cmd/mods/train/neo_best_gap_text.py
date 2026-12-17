# 判断: 差は現在 − 最良で求める。差が 0 以下は「最良を更新」、正なら符号付きで小数第3位まで表す。型違い（bool を含む）は TypeError、非有限の値（nan・inf）は ValueError とする。
import math


# {"責務": "現在の損失と最良の損失の差を表示用の一行文字列にする", "処理": "差（現在 − 最良）を求め、0 以下なら「最良を更新」、正なら「最良より +X.XXX」の形で返す", "引数": {"current": "現在の損失（float。int も可、bool は不可）", "best": "最良の損失（float。int も可、bool は不可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "current か best が数値でない（bool を含む）", "ValueError": "current か best が有限でない（nan・inf）"}}
def best_gap_text(current: float, best: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(current, bool) or not isinstance(current, (int, float)):
        raise TypeError("current は数値で指定してください")
    if isinstance(best, bool) or not isinstance(best, (int, float)):
        raise TypeError("best は数値で指定してください")
    # nan や inf は差を意味のある値にできないので拒否する
    if not (math.isfinite(current) and math.isfinite(best)):
        raise ValueError("current と best は有限な値である必要があります")
    gap = current - best
    # 差が 0 以下なら現在の値が最良以上の改善になっている
    if gap <= 0:
        return "最良を更新"
    return f"最良より +{gap:.3f}"
