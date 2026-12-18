# 判断: 純粋関数。副作用なし。
# 翻訳元の長さが上限以下かを確かめる（U9067）。通信・保存は行わない。


# {"責務":"_check_int","処理":"値が int（bool を除く）か確かめ、下限より小さければ拒否する","引数":"value: 確かめる値、name: 引数名、minimum: 下限の整数","戻り値":"なし","エラー":"int でない（bool を含む）時は TypeError、下限未満は ValueError"}
def _check_int(value, name, minimum):
    # bool は int の部分集合だが、長さとしては意味が無いので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は int で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":"翻訳元の長さ（字）が上限以下かを確かめ、結果を辞書で返す","処理":"長さを 0 以上、上限を 1 以上の整数として確かめ、長さが上限より大きければ問題を一つ入れる","引数":"length: 翻訳元の長さ（int、0 以上）、limit: 上限（int、1 以上）","戻り値":"ok（bool）と problems（問題の文字列のリスト）を持つ辞書","エラー":"型が違う時は TypeError、範囲外の値は ValueError"}
def neo_translate_length_check(length, limit):
    _check_int(length, "length", 0)
    _check_int(limit, "limit", 1)
    problems = []
    # 上限と同じ長さは許容する（以下なら ok）
    if length > limit:
        problems.append("翻訳元が長すぎる")
    return {"ok": not problems, "problems": problems}
