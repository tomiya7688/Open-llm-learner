# 判断: 今回の値と最良の値は int または float（bool は不可）。どちらかが負の時は ValueError、nan と inf も ValueError とする。小さいほど良いので、今回が最良より小さい時だけ更新とし、同じ値は更新しない。
import math


# {"責務": "今回の値が最良の値を更新したかを判定し、表示用の文言を添える", "処理": "両方の値を検査し、今回が最良より小さい時だけ improved を True にする", "引数": {"current": "今回の値。0 以上の int または float（bool は不可）", "best": "これまでの最良の値。0 以上の int または float（bool は不可）"}, "戻り値": "{\"improved\": bool, \"text\": str}。更新時は text が「最良を更新」、それ以外は「最良を更新せず」", "エラー": {"TypeError": "current または best が数値でない、または bool", "ValueError": "current または best が負、nan、inf"}}
def improve_check(current: float, best: float) -> dict:
    # 両方の値を検査する。順番は current、best の順にそろえる
    _require_non_negative_number(current, "current")
    _require_non_negative_number(best, "best")
    # 小さいほど良いので、今回が最良より小さい時だけ更新とする
    # 同じ値は改善ではないため、更新しない扱いにする
    improved = current < best
    text = "最良を更新" if improved else "最良を更新せず"
    return {"improved": improved, "text": text}


# {"責務": "数値の型と値の範囲を検査する", "処理": "bool と数値以外を TypeError、負・nan・inf を ValueError にする", "引数": {"value": "検査する値", "name": "エラー文に出す引数名"}, "戻り値": "なし（問題がなければ何もしない）", "エラー": {"TypeError": "value が int/float でない、または bool", "ValueError": "value が負、nan、inf"}}
def _require_non_negative_number(value, name: str) -> None:
    # bool は int の仲間だが、数値として扱うと誤判定につながるため除外する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は int または float で指定してください")
    # nan は比較が常に偽になるため、大小判定を壊さないよう先に拒否する
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name} は有限な値である必要があります")
    # 損失や誤差は負にならない前提なので、負の値は範囲外として拒否する
    if value < 0:
        raise ValueError(f"{name} は 0 以上である必要があります")
