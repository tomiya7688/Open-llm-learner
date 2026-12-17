# 判断: 未指定（None）と文字列は TypeError とする。bool は数値として扱わない。0 は「クリップなし」として有効にし、note にその旨を入れる。負・NaN・無限大は problems に入れて返し、note は空文字にする。
import math


# {"責務": "勾配クリップの値が 0 以上かを検査し、表示用の注記を作る", "処理": "数値型を確認し、有限かつ 0 以上かを判定する。0 なら「クリップなし」、正なら切る値を注記にする", "引数": {"max_norm": "勾配クリップの値（勾配ノルムの上限）。0 以上の int または float"}, "戻り値": "ok、problems、note（表示用の注記。問題がある時は空文字）を持つ dict", "エラー": {"TypeError": "max_norm が数値でない、または bool である"}}
def neo_grad_clip_check(max_norm: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(max_norm, bool) or not isinstance(max_norm, (int, float)):
        raise TypeError("max_norm は数値で指定してください")

    problems = []
    note = ""
    # NaN と無限大は大小比較の前に問題にする（無限大を「切らない」と解釈すると設定の意図が曖昧になるため）
    if isinstance(max_norm, float) and not math.isfinite(max_norm):
        problems.append("勾配クリップの値は有限な数で指定してください")
    # 負の上限は勾配を切る意味を持たないため、0 以上を求める
    elif max_norm < 0:
        problems.append("勾配クリップの値は 0 以上で指定してください")
    # 0 はクリップしないことを表す。値が 0 だと「0 で切る」と誤読されやすいため、注記で明示する
    elif max_norm == 0:
        note = "クリップなし"
    # 正の値は勾配ノルムをその値で切ることを注記にする（:g で桁の余分な 0 を落とす）
    else:
        note = f"勾配ノルムを {max_norm:g} で切る"

    # 問題が無い時だけ ok を True にする
    return {"ok": len(problems) == 0, "problems": problems, "note": note}
