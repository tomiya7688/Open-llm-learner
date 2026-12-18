# 判断: 純粋関数。副作用なし。
# 取り消せない操作が承認なしに実行されないかを判定する（U9197）。承認が必要な時だけ問題を返す。
# {"責務":"取り消せない操作で承認がない時に、承認が必要と判定する","処理":"取り消せず未承認なら「承認が必要」を問題に入れ、それ以外は ok にする","引数":"irreversible: 取り消せない操作か（bool）、approved: 承認の有無（bool）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"TypeError: どちらかが bool でない場合"}


# {"責務":"取り消せない操作の承認の要否を判定する","処理":"型を検査し、取り消せず未承認の時だけ問題を返す","引数":"irreversible: 取り消せない操作か（bool）、approved: 承認の有無（bool）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"TypeError: bool でない場合"}
def neo_agent_confirm_needed_check(irreversible: bool, approved: bool) -> dict:
    # 型を先に確認する（bool 以外は int を含めて拒否する）
    if not isinstance(irreversible, bool):
        raise TypeError("irreversible は bool で指定してください")
    if not isinstance(approved, bool):
        raise TypeError("approved は bool で指定してください")
    # 取り消せず未承認の時だけ承認を求める
    if irreversible and not approved:
        return {"ok": False, "problems": ["承認が必要"]}
    return {"ok": True, "problems": []}
