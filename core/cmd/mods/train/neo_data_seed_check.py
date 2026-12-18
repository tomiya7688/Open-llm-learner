# 判断: 純粋関数。副作用なし。
# 補足: データの分け方の種は 0 以上 2^32 − 1 以下の int なら ok とする。範囲外は problems に入れる。

# 分け方の種の上限（2^32 − 1）
_SEED_MAX = 2**32 - 1


# {"責務":"データの分け方の種が範囲内かを検査する","処理":"型（bool を除く int）を確かめ、0 以上 2^32 − 1 以下なら ok、外れたら範囲の問題を入れて返す","引数":{"seed":"分け方の種。int（bool 不可）"},"戻り値":{"ok":"範囲内なら true","problems":"範囲外の時だけ「種が 0 以上 2^32 − 1 以下ではない」を入れた list"},"エラー":"int でない（bool を含む）時は TypeError"}
def neo_data_seed_check(seed: int) -> dict:
    # 型を先に確認する（bool は int 扱いのため除外する）
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int で指定してください")
    # 範囲内なら ok、範囲外なら問題を一つ入れる
    if 0 <= seed <= _SEED_MAX:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["種が 0 以上 2^32 − 1 以下ではない"]}
