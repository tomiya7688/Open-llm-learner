# 判断: 純粋関数。副作用なし。


# {"責務":"再開位置が総ステップより手前にあるかを検査する","処理":"両引数の型と範囲を確認し、再開 step が総 step 未満なら ok、以上なら problems に理由を入れる","引数":"step: 再開の step（int 0 以上）。total_steps: 総 step（int 1 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"bool・非 int は TypeError。範囲外は ValueError"}
def neo_resume_point_check(step: int, total_steps: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    for name, value in (("step", step), ("total_steps", total_steps)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 範囲を確認する（step は 0 以上、total_steps は 1 以上）
    if step < 0:
        raise ValueError("step は 0 以上で指定してください")
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上で指定してください")
    # 総 step 未満なら続きから再開できる
    if step < total_steps:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["再開位置が終わりを超える"]}
