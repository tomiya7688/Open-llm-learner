# 判断: 未指定（None）と文字列は TypeError とする。bool は数値として扱わない。0.0 は「ウォームアップなし」として有効にする。範囲外や NaN・無限大は problems に入れて返す。
import math


# {"責務": "ウォームアップの割合が 0 以上 0.3 以下にあるかを検査する", "処理": "数値型を確認し、有限かつ 0.0 以上 0.3 以下かを判定して problems を組み立てる", "引数": {"ratio": "全ステップに対するウォームアップの割合。int または float"}, "戻り値": "ok（問題が無ければ True）と problems（日本語の問題文のリスト）を持つ dict", "エラー": {"TypeError": "ratio が数値でない、または bool である"}}
def neo_warmup_ratio_check(ratio: float) -> dict:
    # 型を先に確認する（bool は 0 や 1 として通ってしまうため弾く）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")

    problems = []
    # NaN と無限大は範囲比較の前に問題にする（比較結果が意味を持たないため）
    if isinstance(ratio, float) and not math.isfinite(ratio):
        problems.append("ウォームアップの割合は有限な数で指定してください")
    # 0.0 は「ウォームアップなし」を表す正当な値なので、下限は含める
    # 上限 0.3 は、全体の 3 割を超えると学習率が上がり切らない期間が長くなりすぎるための目安
    elif not (0.0 <= ratio <= 0.3):
        problems.append("ウォームアップの割合は 0.0〜0.3 の範囲で指定してください")

    # 問題が無い時だけ ok を True にする
    return {"ok": len(problems) == 0, "problems": problems}
