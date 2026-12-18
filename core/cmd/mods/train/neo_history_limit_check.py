# 判断: 純粋関数。副作用なし。
# {"責務":"履歴件数が上限以下かを検査する","処理":"型と範囲を検査し、件数が上限以下なら ok、超えたら problems に「履歴が上限超過」を入れて返す","引数":{"count":"履歴の件数（int 0 以上。bool は不可）","limit":"上限（int 1 以上。bool は不可）"},"戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":{"TypeError":"count か limit が int 以外、または bool","ValueError":"count が 0 未満、または limit が 1 未満"}}
def neo_history_limit_check(count: int, limit: int) -> dict:
    # bool は int として扱わず、型の誤りを先に弾く
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("履歴の件数は整数で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("上限は整数で指定してください")
    # 件数は 0 以上、上限は 1 以上が仕様。範囲外は値の誤りとして ValueError にする
    if count < 0:
        raise ValueError("履歴の件数は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("上限は 1 以上である必要があります")
    # 上限と同数は許容し、上限を超えた時だけ問題として記録する
    if count <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["履歴が上限超過"]}
