# 判断: 乱数の種は 0〜4294967295（32 ビット符号なし整数）の int とする。float や文字列、bool は TypeError とし、範囲外の整数は例外にせず problems に記録する。
# 範囲の下限と上限（両端を含む）
MIN_SEED = 0
MAX_SEED = 4294967295


# {"責務": "乱数の種を検査し、ok と問題点の一覧を返す", "処理": "型を確認したうえで 0〜4294967295 の範囲に入るかを調べ、範囲外は問題文として集める", "引数": {"seed": "乱数の種。int（bool は不可）"}, "戻り値": "ok（問題が無ければ True）と problems（日本語の問題文の一覧）を持つ dict", "エラー": {"TypeError": "seed が int でない、または bool"}}
def check_seed(seed: int) -> dict:
    # 型を先に確認する（float の 1.0 や bool の True は種として扱わない）
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int で指定してください")

    # 範囲外の値は問題として集める
    problems = []
    if seed < MIN_SEED:
        problems.append(f"seed は {MIN_SEED} 以上である必要があります（指定値: {seed}）")
    if seed > MAX_SEED:
        problems.append(f"seed は {MAX_SEED} 以下である必要があります（指定値: {seed}）")

    # 問題が無い時だけ ok にする
    return {"ok": not problems, "problems": problems}
