# 判断: 未指定（None）や文字列などは TypeError とする。bool は数値として扱わず TypeError にする。小数の float（10.0 など）も整数ではないため TypeError とする。範囲外（1 未満・1000 超）は例外にせず、problems に理由を入れて返す（1 以上 1000 以下、両端を含む）。
from typing import Any


# {"責務": "エポック数（1 以上 1000 以下の整数）を検査する", "処理": "型を確認したのち、範囲を判定し、問題の説明文を problems に集める", "引数": {"value": "エポック数。int のみ。bool と float は不可"}, "戻り値": {"ok": "problems が空なら True", "problems": "問題の説明文のリスト（空なら問題なし）"}, "エラー": {"TypeError": "value が int でない、または bool である"}}
def epoch_count_check(value: Any) -> dict:
    # 型を先に確認する。bool は int の派生型なので、int 判定より前に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("value は int で指定してください")

    # 問題の説明文を集めるリスト。範囲外は例外にせず、理由を添えて返す
    problems = []

    # 0 エポックは学習が一度も行われないため、最小は 1 とする
    if value < 1:
        problems.append(f"エポック数は 1 以上である必要があります（指定値: {_show(value)}）")
    # 1000 を超えると、学習時間と過学習の見極めが現実的でないため上限を置く
    elif value > 1000:
        problems.append(f"エポック数は 1000 以下である必要があります（指定値: {_show(value)}）")

    # 問題が一つも無ければ ok を True にする。1 と 1000 ちょうどは境界として許す
    return {"ok": not problems, "problems": problems}


# {"責務": "問題文に入れる整数の表示を整える", "処理": "そのまま十進数の文字列にする。桁区切りは付けない", "引数": {"value": "表示する整数"}, "戻り値": "表示用の文字列", "エラー": {}}
def _show(value: int) -> str:
    # 整数は str をそのまま使う。桁区切りを付けると、入力値との照合がしにくくなるため
    return str(value)
