# 判断: 最初と最後の差の絶対値が 1e-6 未満なら横ばいとする。損失は数値の一覧（bool を除く）で、2 件未満は ValueError、型違いは TypeError、有限でない値も ValueError とする。


# {"責務": "損失の推移を一言の状態ラベルにする", "処理": "最初と最後の損失の差を求め、差の絶対値が 1e-6 未満なら「横ばい」、下がっていれば「改善中」、上がっていれば「悪化中」を返す", "引数": {"losses": "損失の一覧（float または int）。2 件以上"}, "戻り値": "「改善中」「横ばい」「悪化中」のいずれか", "エラー": {"TypeError": "losses が list でない、または要素が数値でない（bool を含む）", "ValueError": "losses が 2 件未満、または要素が有限でない"}}
import math


def neo_loss_trend_label(losses: list) -> str:
    # 型を先に確認する（一覧と各要素の数値を確認し、bool は数値として扱わない）
    if not isinstance(losses, list):
        raise TypeError("losses は list で指定してください")
    for value in losses:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("losses の要素は数値で指定してください")
    # 値の範囲を確認する
    if len(losses) < 2:
        raise ValueError("losses は 2 件以上である必要があります")
    for value in losses:
        if not math.isfinite(value):
            raise ValueError("losses の要素は有限な値である必要があります")
    # 最初と最後の差で状態を決める
    diff = losses[-1] - losses[0]
    if abs(diff) < 1e-6:
        return "横ばい"
    if diff < 0:
        return "改善中"
    return "悪化中"
