# 判断: 損失の要素は int と float を数値として扱い（bool は拒否）、非有限値は ValueError とする。patience が 1 未満も ValueError とし、前の件数が無い時は False を返す。
import math


# {"責務": "直近 patience 件に改善が無いかを判定する", "処理": "直近 patience 件の最小値が、それより前の最小値以上なら改善なしとして True を返す。前の件数が無ければ False を返す", "引数": {"losses": "損失の一覧（int または float の list）", "patience": "見る件数。1 以上の int"}, "戻り値": "改善なしなら True、それ以外は False", "エラー": {"TypeError": "losses が list でない、要素が数値でない（bool を含む）、または patience が int でない（bool を含む）", "ValueError": "patience が 1 未満、または損失に有限でない値がある"}}
def neo_early_stop_check(losses: list, patience: int) -> bool:
    # 型を先に確認する（bool は数値として扱わない）
    if not isinstance(losses, list):
        raise TypeError("losses は list で指定してください")
    if isinstance(patience, bool) or not isinstance(patience, int):
        raise TypeError("patience は int で指定してください")
    for value in losses:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("losses の要素は数値で指定してください")
    # 値の範囲を確認する
    for value in losses:
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("losses は有限な値である必要があります")
    if patience < 1:
        raise ValueError("patience は 1 以上である必要があります")
    # 前の件数が無ければ比較できないので False にする
    if len(losses) <= patience:
        return False
    # 直近 patience 件と、それより前の件を分けて最小値を比べる
    recent = losses[-patience:]
    earlier = losses[:-patience]
    return min(recent) >= min(earlier)
