# 判断: 未指定（None）と小数は TypeError とする。bool は整数として扱わない。範囲外の値は ValueError ではなく problems に入れて返す。
import math


# {"責務": "チェックポイントの保存間隔（ステップ数）が設定可能な範囲にあるかを検査する", "処理": "int 型を確認し、1 以上 1000000 以下かを判定して problems を組み立てる", "引数": {"interval_steps": "保存間隔のステップ数。int"}, "戻り値": "ok（問題が無ければ True）と problems（日本語の問題文のリスト）を持つ dict", "エラー": {"TypeError": "interval_steps が int でない、または bool である"}}
def neo_ckpt_interval_check(interval_steps: int) -> dict:
    # 型を先に確認する（bool は int の仲間だが、フラグの取り違えを防ぐため弾く）
    if isinstance(interval_steps, bool) or not isinstance(interval_steps, int):
        raise TypeError("interval_steps は int で指定してください")

    problems = []
    # 下限は 1 ステップ。0 以下は「毎ステップ保存」とも「保存しない」とも読めるため範囲外にする
    # 上限は 1000000 ステップ。これより大きいと、学習の途中で一度も保存されないおそれがあるため範囲外にする
    if not (1 <= interval_steps <= 1000000):
        problems.append("保存間隔は 1〜1000000 ステップの範囲で指定してください")

    # 問題が無い時だけ ok を True にする
    return {"ok": len(problems) == 0, "problems": problems}
