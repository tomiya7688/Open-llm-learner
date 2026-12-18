# 判断: 純粋関数。副作用なし。
# 要約の長さと元の長さの比が 0.05〜0.5 かを確かめる（U9070）。通信・保存は行わない。


# {"責務":"_check_int","処理":"値が int（bool を除く）か確かめ、下限より小さければ拒否する","引数":"value: 確かめる値、name: 引数名、minimum: 下限の整数","戻り値":"なし","エラー":"int でない（bool を含む）時は TypeError、下限未満は ValueError"}
def _check_int(value, name, minimum):
    # bool は int の部分集合だが、長さとしては意味が無いので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は int で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":"要約の長さと元の長さの比が 0.05〜0.5 の範囲かを確かめ、結果を辞書で返す","処理":"両方を整数として確かめ、割り算を使わず 20 倍・2 倍の整数比較で範囲を判定する。範囲外なら問題を一つ入れる","引数":"summary_len: 要約の長さ（int、0 以上）、source_len: 元の長さ（int、1 以上）","戻り値":"ok（bool）と problems（問題の文字列のリスト）を持つ辞書","エラー":"型が違う時は TypeError、範囲外の値は ValueError","補足":"境界の 0.05 と 0.5 は範囲に含む。小数の誤差を避けるため整数の比較にする"}
def neo_summary_ratio_check(summary_len, source_len):
    _check_int(summary_len, "summary_len", 0)
    _check_int(source_len, "source_len", 1)
    problems = []
    # 比 ≥ 0.05 は 20 倍した要約が元以上、比 ≤ 0.5 は 2 倍した要約が元以下と同じ意味
    if not (summary_len * 20 >= source_len and summary_len * 2 <= source_len):
        problems.append("要約の長さが範囲外")
    return {"ok": not problems, "problems": problems}
