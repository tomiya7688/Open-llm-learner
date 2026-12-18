# 判断: 純粋関数。副作用なし。
# {"責務":"計画の完了段階数を「N/M 段階 完了」の文字列にする","処理":"done と total の型と範囲を確かめ、done が total を超えたら拒否してから文字列を組み立てる","引数":"done は完了の段階数（int、0 以上）、total は全体の段階数（int、1 以上）","戻り値":"「N/M 段階 完了」の文字列","エラー":"型が違う（bool を含む）時は TypeError。done が負、total が 1 未満、または done が total を超える時は ValueError"}
def neo_agent_plan_progress_text(done: int, total: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(done, bool) or not isinstance(done, int):
        raise TypeError("done は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 範囲を確認する
    if done < 0:
        raise ValueError("done は 0 以上である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if done > total:
        raise ValueError("done は total 以下である必要があります")
    return f"{done}/{total} 段階 完了"
