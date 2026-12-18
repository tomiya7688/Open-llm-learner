# 判断: 純粋関数。副作用なし。
# 画像の種が 0 以上 2^32 − 1 以下かを検査する。

# 画像の種の最小値
_SEED_MIN = 0
# 画像の種の最大値（32 ビット符号なしの上限）
_SEED_MAX = 2**32 - 1


# {"責務":"画像の種が bool でない int であるかを確かめる","処理":"bool と int 以外（None を含む）を TypeError にする","引数":{"value":"検査する値"},"戻り値":"なし（問題があれば例外）","エラー":{"TypeError":"int 以外、または bool"}}
def _require_int(value) -> None:
    # bool は int の部分類なので、int 判定の前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("seed は int で指定してください")


# {"責務":"画像の種が 0 以上 2^32 − 1 以下かを検査し、ok と問題の一覧を返す","処理":"型を検査し、範囲外なら problems に「種が範囲外」を入れる","引数":{"seed":"画像の種（int）"},"戻り値":"ok（bool）と problems（str の一覧）を持つ辞書","エラー":{"TypeError":"seed が int 以外（None を含む）、または bool"}}
def neo_chat_image_seed_check(seed: int) -> dict:
    # 型を先に確かめ、不正な値で比較しない
    _require_int(seed)
    # 範囲内なら問題なし、範囲外なら問題を1件入れる
    problems = []
    if seed < _SEED_MIN or seed > _SEED_MAX:
        problems.append("種が範囲外")
    return {"ok": not problems, "problems": problems}
