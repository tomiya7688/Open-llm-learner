# 判断: 未指定（None）や文字列は TypeError とする。int は 1 や 2 のような数値として受け入れ、bool は数値として扱わない。1.0〜2.0 の範囲外は例外にせず problems に記録する。NaN と無限大は大小を比べられないため ValueError とする。
import math

# 繰り返し罰則の許容範囲（両端を含む）
MIN_PENALTY = 1.0
MAX_PENALTY = 2.0


# {"責務": "繰り返し罰則の値を検査し、ok と問題点の一覧を返す", "処理": "型を確認し、有限な数であることを確かめてから 1.0〜2.0 の範囲に入るかを調べる。範囲外は問題文として集める", "引数": {"value": "繰り返し罰則。int または float（bool は不可）"}, "戻り値": "ok（問題が無ければ True）と problems（日本語の問題文の一覧）を持つ dict", "エラー": {"TypeError": "value が数値でない、または bool", "ValueError": "value が NaN または無限大"}}
def check_repeat_penalty(value: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("repeat_penalty は数値で指定してください")
    # NaN と無限大は範囲と比べられないため値エラーにする
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("repeat_penalty は有限な値である必要があります")

    # 範囲外の値は例外にせず、検査結果の問題として集める
    problems = []
    if value < MIN_PENALTY:
        problems.append(
            f"repeat_penalty は {MIN_PENALTY} 以上である必要があります（指定値: {value}）"
        )
    if value > MAX_PENALTY:
        problems.append(
            f"repeat_penalty は {MAX_PENALTY} 以下である必要があります（指定値: {value}）"
        )

    # 問題が一つも無ければ ok にする
    return {"ok": not problems, "problems": problems}
