# 判断: 純粋関数。副作用なし。
# {"責務":"再開する段階が全体の手順数の範囲内にあるかを判定する","処理":"stage が total 未満なら ok、以上なら problems に「再開段階が手順数以上です」を入れて返す","引数":"stage: 再開の段階（int、0 以上）、total: 全体の手順数（int、0 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"TypeError: stage または total が int でない場合、または bool の場合。ValueError: stage または total が負の場合"}
def neo_agent_resume_check(stage: int, total: int) -> dict:
    # 型を先に確認する（bool は int の一種だが拒否する）
    if isinstance(stage, bool) or not isinstance(stage, int):
        raise TypeError("stage は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if stage < 0:
        raise ValueError("stage は 0 以上である必要があります")
    if total < 0:
        raise ValueError("total は 0 以上である必要があります")
    # 手順数未満なら ok、以上なら問題として返す
    if stage < total:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["再開段階が手順数以上です"]}
