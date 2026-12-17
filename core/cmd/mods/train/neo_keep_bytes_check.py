# 判断: 未指定（None）と文字列は TypeError とする。数値は int と float を受け付け、bool は数値として扱わない。範囲外や NaN・無限大は ValueError ではなく problems に入れて返す。
import math


# {"責務": "チェックポイントの保持容量（GB）が設定可能な範囲にあるかを検査する", "処理": "数値型を確認し、有限かつ 0.1 以上 10000 以下かを判定して problems を組み立てる", "引数": {"keep_gb": "保持する容量（GB）。int または float"}, "戻り値": "ok（問題が無ければ True）と problems（日本語の問題文のリスト）を持つ dict", "エラー": {"TypeError": "keep_gb が数値でない、または bool である"}}
def neo_keep_bytes_check(keep_gb: float) -> dict:
    # 型を先に確認する（bool は True が 1 として通るため、数値扱いにしない）
    if isinstance(keep_gb, bool) or not isinstance(keep_gb, (int, float)):
        raise TypeError("keep_gb は数値で指定してください")

    problems = []
    # 浮動小数の NaN と無限大は範囲比較が意味を持たないため、先に有限性だけを問題にする
    if isinstance(keep_gb, float) and not math.isfinite(keep_gb):
        problems.append("保持容量は有限な数で指定してください")
    # elif にして、有限性の問題と範囲の問題を二重に出さないようにする
    elif not (0.1 <= keep_gb <= 10000):
        problems.append("保持容量は 0.1〜10000 GB の範囲で指定してください")

    # 問題が一件も無い時だけ ok を True にする（呼び出し側が problems の中身を見なくても判断できる）
    return {"ok": len(problems) == 0, "problems": problems}
