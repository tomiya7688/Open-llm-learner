# 判断: 未指定（None）や文字列などの数値以外は TypeError とする。bool は数値として扱わない。int と float は受け付ける。範囲外（1e-7 未満・1.0 超）、NaN は例外にせず problems に理由を入れる。text は有限な値なら範囲外でも '.2e' 形式で作り、NaN と無限大は空文字にする。
import math


# {"責務": "学習率（1e-7 以上 1.0 以下）を検査し、表示用の文字列も作る", "処理": "型を確認し、有限性と範囲を判定して problems を集める。有限な値は '.2e' 形式の text も作る", "引数": {"value": "学習率。float または int。bool は不可"}, "戻り値": {"ok": "problems が空なら True", "problems": "問題の説明文のリスト（空なら問題なし）", "text": "'.2e' 形式の表示文字列。有限でない値は空文字"}, "エラー": {"TypeError": "value が数値でない、または bool である"}}
def learning_rate_check(value: float) -> dict:
    # 型を先に確認する。bool は int の一種なので、数値の判定より前に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value は数値で指定してください")

    # 問題の説明文を集めるリスト。範囲外は例外にせず、理由を添えて返す
    problems = []

    # NaN と無限大は大小比較が意味を持たないため、範囲判定より前に弾く
    if isinstance(value, float) and not math.isfinite(value):
        problems.append("学習率は有限な数である必要があります")
    # 1e-7 未満は更新がほとんど進まず学習が止まって見えるため、下限を置く
    elif value < 1e-7:
        problems.append(f"学習率は 1e-7 以上である必要があります（指定値: {_show(value)}）")
    # 1.0 を超えると重みが発散しやすいため、上限を置く。1.0 ちょうどは境界として許す
    elif value > 1.0:
        problems.append(f"学習率は 1.0 以下である必要があります（指定値: {_show(value)}）")

    # 表示用の text は有限な値のときだけ作る。NaN を '.2e' にすると nan になり意味が無いため
    text = _format_text(value)

    # 問題が一つも無ければ ok を True にする
    return {"ok": not problems, "problems": problems, "text": text}


# {"責務": "学習率を '.2e' 形式の表示文字列にする", "処理": "有限な値だけを '.2e' で整形し、有限でない値は空文字を返す", "引数": {"value": "整形する学習率"}, "戻り値": "表示用の文字列。有限でなければ空文字", "エラー": {}}
def _format_text(value) -> str:
    # 有限でない値は整形の対象外とし、空文字にする
    if isinstance(value, float) and not math.isfinite(value):
        return ""
    # '.2e' は仮数部 2 桁の指数表記（例: 1.00e-04）。学習率の桁を揃えて比べやすくするため
    return format(float(value), ".2e")


# {"責務": "問題文に入れる数値の表示を整える", "処理": "一般形式の g で桁を詰めて文字列にする", "引数": {"value": "表示する数値"}, "戻り値": "表示用の文字列", "エラー": {}}
def _show(value) -> str:
    # 問題文は g 形式にして、1e-08 のような極端な値も短く読めるようにする
    return f"{value:g}"
