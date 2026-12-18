# 判断: 純粋関数。副作用なし。
# 最良との差が 0 以上 100 以下かを検査する。範囲外は問題として返す。


# {"責務":"最良との差が許容範囲にあるかを検査する","処理":"gap が 0 以上 100 以下なら ok とする。範囲外なら問題を一つ入れて返す","引数":{"gap":"最良との差。float（int も可、bool は不可）"},"戻り値":"{\"ok\": true, \"problems\": []} または {\"ok\": false, \"problems\": [\"差が範囲外\"]}","エラー":{"TypeError":"gap が数値でない（bool を含む）"}}
def neo_eval_gap_check(gap: float) -> dict:
    # 型を先に確認する（bool は int の一種なので拒否する）
    if isinstance(gap, bool) or not isinstance(gap, (int, float)):
        raise TypeError("gap は float で指定してください")
    # 0 以上 100 以下の範囲かを確かめる
    if 0 <= gap <= 100:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["差が範囲外"]}
