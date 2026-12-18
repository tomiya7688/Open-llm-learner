# 判断: 使用率は int の 0〜100 だけを受け付け、90 以上を混雑とする。範囲外は ValueError とし、bool は数値として扱わない。
# 混雑の水準（しきい値）は 90 で固定する。


# {"責務": "GPU 使用率が混雑の水準かを判定する", "処理": "使用率の型と範囲を確かめ、90 以上なら problems に「GPU が混雑」を入れて ok を False にする", "引数": {"util": "GPU 使用率（%）。0〜100 の int"}, "戻り値": "ok（bool）と problems（list の文字列）を持つ辞書", "エラー": {"TypeError": "util が int でない（bool を含む）", "ValueError": "util が 0〜100 の範囲外"}}
def neo_gpu_util_check(util: int) -> dict:
    # 型を先に確認する（bool は int ではなく拒否する）
    if isinstance(util, bool) or not isinstance(util, int):
        raise TypeError("util は int で指定してください")
    # 値の範囲を確認する
    if util < 0 or util > 100:
        raise ValueError("util は 0〜100 の範囲で指定してください")
    # 90 以上なら混雑として問題を一つ記録する
    problems = []
    if util >= 90:
        problems.append("GPU が混雑")
    return {"ok": len(problems) == 0, "problems": problems}
