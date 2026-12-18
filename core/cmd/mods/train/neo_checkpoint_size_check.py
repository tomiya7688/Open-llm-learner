# 判断: 純粋関数。副作用なし。
# チェックポイントの合計が保存の上限以下かを検査する（U9108）。外部への通信・保存は行わない。


# 整数（int）を検める。bool は int として扱わず、型違いは TypeError、範囲外は ValueError にする
def _check_int(value, name, minimum):
    # bool は int の仲間だが数値として扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + "は整数で指定してください")
    if value < minimum:
        raise ValueError(name + "は " + str(minimum) + " 以上にしてください")
    return value


# {"責務":"チェックポイントの合計が保存の上限以下かを検査する","処理":"1件の大きさと件数上限から合計を求め、上限以下なら ok、超えたら保存の合計が上限を超えると記録する","引数":"size_bytes: 1件の大きさ（int、0 以上、バイト）、keep_count: 件数上限（int、1 以上）、limit_bytes: 合計の上限（int、0 以上、バイト）","戻り値":"ok（bool）と problems（文字列のリスト）を持つ辞書","エラー":"型が違う時は TypeError、範囲外の時は ValueError"}
def check_checkpoint_size(size_bytes, keep_count, limit_bytes):
    # 各値を整数として確かめる
    size = _check_int(size_bytes, "1件の大きさ", 0)
    count = _check_int(keep_count, "件数上限", 1)
    limit = _check_int(limit_bytes, "合計の上限", 0)
    problems = []
    # 合計は 1件の大きさ × 件数上限。上限ちょうどは許容する
    if size * count > limit:
        problems.append("保存の合計が上限を超える")
    return {"ok": not problems, "problems": problems}
