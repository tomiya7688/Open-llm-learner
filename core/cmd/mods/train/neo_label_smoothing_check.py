# 判断: 未指定（None）や文字列などの数値以外は TypeError とする。bool は数値として扱わない。int と float は受け付ける。0 未満・0.3 を超える値、NaN は例外にせず、problems に理由を入れて返す（0 以上 0.3 以下、両端を含む）。
import math


# {"責務": "ラベル平滑化の値（0 以上 0.3 以下）を検査する", "処理": "型を確認したのち、有限性と範囲を判定し、問題の説明文を problems に集める", "引数": {"value": "ラベル平滑化の値。float または int。bool は不可"}, "戻り値": {"ok": "problems が空なら True", "problems": "問題の説明文のリスト（空なら問題なし）"}, "エラー": {"TypeError": "value が数値でない、または bool である"}}
def label_smoothing_check(value: float) -> dict:
    # 型を先に確認する。bool は int の一種なので、数値の判定より前に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value は数値で指定してください")

    # 問題の説明文を集めるリスト。範囲外は例外にせず、理由を添えて返す
    problems = []

    # NaN と無限大は大小比較が意味を持たないため、範囲判定より前に弾く
    if isinstance(value, float) and not math.isfinite(value):
        problems.append("ラベル平滑化は有限な数である必要があります")
    # 負の平滑化は、正解ラベルをさらに鋭くする向きになり目的と逆なので許さない
    elif value < 0:
        problems.append(f"ラベル平滑化は 0 以上である必要があります（指定値: {_show(value)}）")
    # 0.3 を超えると正解の確率が下がりすぎ、予測の確信度が過小になるため許さない
    elif value > 0.3:
        problems.append(
            f"ラベル平滑化は 0.3 以下である必要があります（指定値: {_show(value)}。"
            "正解の確率が下がりすぎ、確信度が過小になるためです）"
        )

    # 問題が一つも無ければ ok を True にする。0 と 0.3 ちょうどは境界として許す
    return {"ok": not problems, "problems": problems}


# {"責務": "問題文に入れる数値の表示を整える", "処理": "一般形式の g で桁を詰めて文字列にする", "引数": {"value": "表示する数値"}, "戻り値": "表示用の文字列", "エラー": {}}
def _show(value) -> str:
    # 表示は g 形式にする。入力の桁をそのまま見せられ、利用者が取り違えにくいため
    return f"{value:g}"
