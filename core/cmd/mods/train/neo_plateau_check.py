# 判断: values は int/float（bool 不可）の list、n は int（bool 不可）で 2 以上、eps は int/float（bool 不可）で 0 以上とする。n が 2 未満、eps が負、nan・inf は ValueError。要素数が n 未満の時は plateau False とし、理由を problems に入れる。
import math


# {"責務": "直近の値が横ばい（停滞）しているかを判定する", "処理": "入力を検査し、末尾 n 個の最大と最小の差が eps 以下なら plateau を True にする。要素数が足りない時は理由を problems に入れる", "引数": {"values": "直近の値の list（int または float）", "n": "見る窓幅。2 以上の int", "eps": "許容差。0 以上の int または float"}, "戻り値": "{\"plateau\": bool, \"problems\": list}。問題がなければ problems は空", "エラー": {"TypeError": "values が list でない、要素が数値でない、n が int でない、eps が数値でない（bool を含む）", "ValueError": "n が 2 未満、eps が負、または値が nan・inf"}}
def plateau_check(values: list, n: int, eps: float) -> dict:
    # 型を先に確認する。list 以外や bool は数値として扱わない
    if not isinstance(values, list):
        raise TypeError("values は list で指定してください")
    for v in values:
        _require_number(v, "values の要素")
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n は int で指定してください")
    _require_number(eps, "eps")
    # 範囲は仕様どおり、窓幅は 2 以上、許容差は 0 以上にする
    if n < 2:
        raise ValueError("n は 2 以上である必要があります")
    if eps < 0:
        raise ValueError("eps は 0 以上である必要があります")
    # 要素数が窓幅に届かない時は、停滞とも非停滞とも言えないため False にして理由を残す
    problems: list = []
    if len(values) < n:
        problems.append(f"要素数 {len(values)} が窓幅 {n} に足りません")
        return {"plateau": False, "problems": problems}
    # 末尾 n 個だけを見る。古い値は停滞の判定に使わない
    tail = values[-n:]
    spread = max(tail) - min(tail)
    # 差が許容差以下なら横ばいとみなす（ちょうど eps の時も横ばい）
    return {"plateau": spread <= eps, "problems": problems}


# {"責務": "値が int または float で、bool・nan・inf でないことを確かめる", "処理": "bool と数値以外は TypeError、nan と inf は ValueError にする", "引数": {"value": "検査する値", "name": "エラー文に出す名前"}, "戻り値": "なし（問題がなければ何もしない）", "エラー": {"TypeError": "value が int/float でない、または bool", "ValueError": "value が nan または inf"}}
def _require_number(value, name: str) -> None:
    # bool は int の仲間だが、数値として扱うと誤判定につながるため除外する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は int または float で指定してください")
    # nan と inf は大小比較を壊すため拒否する
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name} は有限な値である必要があります")
