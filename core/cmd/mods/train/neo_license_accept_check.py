# 判断: 利用条件への同意は True のときだけ ok とし、False は検査結果として problems に入れる。bool 以外は同意とみなさず TypeError にする。


# {"責務": "利用条件への同意の有無を検査する", "処理": "accepted が bool か確認し、True なら ok、False なら「利用条件への同意が必要」を problems に入れて返す", "引数": {"accepted": "利用条件に同意したかどうか。bool"}, "戻り値": {"ok": "同意済みなら True", "problems": "問題の一覧（ok のときは空）"}, "エラー": {"TypeError": "accepted が bool でない"}}
def neo_license_accept_check(accepted: bool) -> dict:
    # 型を先に確認する（1 や "yes" などは同意として扱わない）
    if not isinstance(accepted, bool):
        raise TypeError("accepted は bool で指定してください")
    # 同意済みなら問題はない
    if accepted:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["利用条件への同意が必要"]}
