# 判断: 未指定（None）や文字列などの数値以外は TypeError とする。bool は数値として扱わない。int と float は受け付ける。範囲外や NaN は例外にせず、problems に理由を入れて返す（0 以上 1 以下、両端を含む）。
import math


# {"責務": "重み減衰の値（0 以上 1 以下）を検査する", "処理": "型を確認したのち、有限性と範囲を判定し、問題の説明文を problems に集める", "引数": {"value": "重み減衰の値。float または int。bool は不可"}, "戻り値": {"ok": "problems が空なら True", "problems": "問題の説明文のリスト（空なら問題なし）"}, "エラー": {"TypeError": "value が数値でない、または bool である"}}
def weight_decay_check(value: float) -> dict:
    # 型を先に確認する。bool は int の一種なので、数値の判定より前に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value は数値で指定してください")

    # 問題の説明文を集めるリスト。範囲外は例外にせず、呼び出し側が判断できるよう返す
    problems = []

    # NaN と無限大は大小比較が意味を持たないため、範囲判定より前に弾く
    if isinstance(value, float) and not math.isfinite(value):
        problems.append("重み減衰は有限な数である必要があります")
    # 負の値は重みを増やす向きに働き、正則化として意味を持たないため許さない
    elif value < 0:
        problems.append(f"重み減衰は 0 以上である必要があります（指定値: {_show(value)}）")
    # 1 を超えると 1 ステップごとに重みがほぼ消えてしまうため許さない。1 ちょうどは境界として許す
    elif value > 1:
        problems.append(f"重み減衰は 1 以下である必要があります（指定値: {_show(value)}）")

    # 問題が一つも無ければ ok を True にする
    return {"ok": not problems, "problems": problems}


# {"責務": "問題文に入れる数値の表示を整える", "処理": "一般形式の g で桁を詰めて文字列にする。小数の桁数が多い値も読みやすくなる", "引数": {"value": "表示する数値"}, "戻り値": "表示用の文字列", "エラー": {}}
def _show(value) -> str:
    # 表示は g 形式にする。1e-07 のような極端な値も指数表記で短く出せるため
    return f"{value:g}"
