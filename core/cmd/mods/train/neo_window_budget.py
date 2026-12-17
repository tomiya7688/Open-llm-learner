# Neo の実行時間枠の合計分から、一定の step 秒で何回進めるかを求める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 合計分は各枠の minutes を足したものとする（run_windows の戻り値の形）
# 判断: steps は floor(total_minutes × 60 ÷ step_seconds) とし、端数は切り捨てる
# 判断: step_seconds は 0 より大きい有限の数（int か float）だけを受け付ける。0 以下・inf・nan は ValueError にする
# 判断: plan が空の時は total_minutes と steps をともに 0 にする（step_seconds は検査する）

from __future__ import annotations

import math


# {"責務":{"_check_step":"step_seconds の型と値を確かめる"},
#  "処理":["bool を含めて int か float か確かめ、違えば TypeError にする","有限の値で、0 より大きいか確かめ、違えば ValueError にする"],
#  "引数":{"step_seconds":"確かめる値（1 回の step の秒数）"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"step_seconds が int でも float でもない時（bool を含む）","ValueError":"step_seconds が 0 以下、inf または nan の時"},
#  "補足":["steps の割り算の前に使う"]}
def _check_step(step_seconds) -> None:
    # bool は int の一種だが、秒数としては不正なので除く
    if isinstance(step_seconds, bool) or not isinstance(step_seconds, (int, float)):
        raise TypeError("step_seconds は数で指定してください")
    if not math.isfinite(step_seconds) or step_seconds <= 0:
        raise ValueError("step_seconds は 0 より大きい有限の数で指定してください")


# {"責務":{"window_budget":"実行時間枠の合計分と、step 秒ごとに進められる回数を求める"},
#  "処理":["plan が配列か確かめ、各要素が辞書で minutes が 0 以上の整数か確かめる","minutes を合計する","step_seconds を確かめる","合計分 × 60 ÷ step_seconds の端数を切り捨てて steps にする"],
#  "引数":{"plan":"run_windows の戻り値（各要素に minutes がある辞書の配列）","step_seconds":"1 回の step の秒数（0 より大きい有限の数）"},
#  "戻り値":{"total_minutes":"各枠の minutes の合計（整数）","steps":"floor(total_minutes × 60 ÷ step_seconds)（整数）"},
#  "副作用":"なし（引数の配列は変えない）",
#  "エラー":{"TypeError":"plan が配列でない時、要素が辞書でない時、minutes が整数でない時、または step_seconds が数でない時","ValueError":"minutes が負の時、または step_seconds が 0 以下・有限でない時"},
#  "補足":["plan が空なら total_minutes と steps はともに 0"]}
def window_budget(plan: list[dict], step_seconds: float) -> dict:
    # 枠の配列の型を確かめる
    if not isinstance(plan, list):
        raise TypeError("plan は配列で指定してください")

    # 各枠の minutes を合計する
    total_minutes = 0
    for index, window in enumerate(plan):
        label = "plan[" + str(index) + "]"
        if not isinstance(window, dict):
            raise TypeError(label + " は辞書で指定してください")
        if "minutes" not in window:
            raise ValueError(label + " に minutes がありません")
        minutes = window["minutes"]
        if isinstance(minutes, bool) or not isinstance(minutes, int):
            raise TypeError(label + " の minutes は整数で指定してください")
        if minutes < 0:
            raise ValueError(label + " の minutes は 0 以上で指定してください")
        total_minutes += minutes

    # 秒数を確かめてから、回数を求める
    _check_step(step_seconds)
    steps = math.floor(total_minutes * 60 / step_seconds)
    return {"total_minutes": total_minutes, "steps": steps}
