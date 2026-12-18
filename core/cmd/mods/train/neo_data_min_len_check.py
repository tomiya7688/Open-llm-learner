# 判断: 純粋関数。副作用なし。
# 補足: 最小と最大の文字数は 1 以上の int で、最小が最大以下なら ok とする。逆や範囲外は problems に入れる。


# {"責務":"最小と最大の文字数の組が正しいかを検査する","処理":"型を確かめ、それぞれが 1 以上かを見て、最小が最大を超えていないかを見る。問題を list にまとめて返す","引数":{"min_len":"最小の文字数。int（bool 不可）、1 以上","max_len":"最大の文字数。int（bool 不可）、1 以上"},"戻り値":{"ok":"問題が無ければ true","problems":"問題の文字列を入れた list（無ければ空）"},"エラー":"int でない（bool を含む）時は TypeError"}
def neo_data_min_len_check(min_len: int, max_len: int) -> dict:
    # 型を先に確認する（bool は int 扱いのため除外する）
    for name, value in (("min_len", min_len), ("max_len", max_len)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")

    problems = []
    # それぞれ 1 以上であることを確かめる
    if min_len < 1:
        problems.append("最小の文字数は 1 以上ではない")
    if max_len < 1:
        problems.append("最大の文字数は 1 以上ではない")
    # 両方が 1 以上のときだけ大小を比べ、二重の問題にしない
    if min_len >= 1 and max_len >= 1 and min_len > max_len:
        problems.append("最小の文字数が最大の文字数を超えている")

    return {"ok": not problems, "problems": problems}
