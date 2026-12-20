"""学習の残り時間を経過時間から見積もる純粋関数を提供するモジュール。

画面・学習本体からは呼び出さず、単体で検査できる計算だけを持つ。
標準ライブラリのみに依存する。
"""

import math


# estimate_eta
# {
#   "責務": "経過時間と完了ステップ数から、学習の残り秒数を見積もる。",
#   "処理": "done_steps が 0 なら None を返す。それ以外は 1 ステップあたりの平均時間に残りステップ数を掛けて残り秒数とする。",
#   "引数": {
#     "done_steps": "完了したステップ数（0 以上 total_steps 以下の int）。",
#     "total_steps": "全体のステップ数（1 以上の int）。",
#     "elapsed_s": "完了ステップに要した経過秒数（0 以上の有限な数）。"
#   },
#   "戻り値": "残り秒数（float）。done_steps が 0 の時は None。",
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "型が不正（bool を含む）な場合は TypeError。done_steps が負、total_steps が 1 未満、done_steps が total_steps を超える、elapsed_s が負または有限でない場合は ValueError。",
#   "補足": "残り秒 = elapsed_s / done_steps * (total_steps - done_steps)。done_steps が total_steps と等しい時は 0.0 を返す。"
# }
def estimate_eta(done_steps: int, total_steps: int, elapsed_s: float) -> float | None:
    # 型の検査を先に行う。bool は int の部分型だが、数値として扱わない。
    if isinstance(done_steps, bool) or not isinstance(done_steps, int):
        raise TypeError("done_steps は int で指定してください")
    if isinstance(total_steps, bool) or not isinstance(total_steps, int):
        raise TypeError("total_steps は int で指定してください")
    if isinstance(elapsed_s, bool) or not isinstance(elapsed_s, (int, float)):
        raise TypeError("elapsed_s は数値で指定してください")

    # 値の検査。不正な値は計算に入れない。
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上で指定してください")
    if done_steps < 0:
        raise ValueError("done_steps は 0 以上で指定してください")
    if done_steps > total_steps:
        raise ValueError("done_steps は total_steps 以下で指定してください")
    if not math.isfinite(elapsed_s) or elapsed_s < 0:
        raise ValueError("elapsed_s は 0 以上の有限な数で指定してください")

    # 完了ステップが無ければ平均時間を求められないので None とする。
    if done_steps == 0:
        return None

    # 1 ステップあたりの平均時間に残りステップ数を掛けて残り秒数とする。
    remaining_steps = total_steps - done_steps
    return float(elapsed_s / done_steps * remaining_steps)
