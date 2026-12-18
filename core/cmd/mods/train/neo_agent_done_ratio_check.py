# 判断: 純粋関数。副作用なし。
# {"責務":"完了した手順数が全体の手順数を超えていないかを判定する","処理":"done が total 以下なら ok、超えたら problems に「完了数が全体を超えています」を入れて返す","引数":"done: 完了した手順数（int、0 以上）、total: 全体の手順数（int、1 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"TypeError: done または total が int でない場合、または bool の場合。ValueError: done が負、または total が 1 未満の場合"}
def neo_agent_done_ratio_check(done: int, total: int) -> dict:
    # 型を先に確認する（bool は int の一種だが拒否する）
    if isinstance(done, bool) or not isinstance(done, int):
        raise TypeError("done は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if done < 0:
        raise ValueError("done は 0 以上である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    # 全体以下なら ok、超えたら問題として返す
    if done <= total:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["完了数が全体を超えています"]}
