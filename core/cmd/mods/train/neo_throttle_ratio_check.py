# 判断: 純粋関数。副作用なし。

# 使う割合の下限（これより小さい値は仕様外）
_RATIO_MIN = 0.05
# 使う割合の上限（全体を使う値）
_RATIO_MAX = 1.0
# 問題の文言（範囲外の時に出す）
_PROBLEM_RANGE = "使う割合が範囲外"


# {"責務":"使う割合が許容範囲（0.05〜1.0）に入るかを検査する","処理":"数値型（bool 以外の int・float）を確認し、0.05 以上 1.0 以下なら ok。外れたら問題を1件入れる。NaN は範囲外として扱う","引数":{"ratio":"使う割合（float、0.05〜1.0）"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"ratio が数値型でない（bool を含む）"}}
def neo_throttle_ratio_check(ratio: float) -> dict:
    # 型を先に確認する（bool は int 扱いになるため除外する）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は float で指定してください")
    # 比較を否定形で書くと NaN も範囲外として扱える
    problems = []
    if not (_RATIO_MIN <= ratio <= _RATIO_MAX):
        problems.append(_PROBLEM_RANGE)
    return {"ok": not problems, "problems": problems}
