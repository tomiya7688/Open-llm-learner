# 判断: 削る件数は「履歴の件数 − 保持件数」で求め、0 以下なら 0 にする。両方とも int のみ受け付け、bool は整数として扱わない。負の値は仕様外として ValueError にする。


# {"責務": "会話履歴を保持件数に収めるために削る件数を求める", "処理": "型と範囲を確認し、履歴の件数から保持件数を引いた値を返す。0 以下なら 0 を返す", "引数": {"history_count": "履歴の件数。int の 0 以上", "keep_count": "保持する件数。int の 1 以上"}, "戻り値": "削る件数（int、0 以上）", "エラー": {"TypeError": "どちらかが int でない（bool を含む）", "ValueError": "history_count が負、または keep_count が 1 未満"}}
def neo_chat_history_trim_count(history_count: int, keep_count: int) -> int:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(history_count, bool) or not isinstance(history_count, int):
        raise TypeError("history_count は int で指定してください")
    if isinstance(keep_count, bool) or not isinstance(keep_count, int):
        raise TypeError("keep_count は int で指定してください")
    # 値の範囲を確認する
    if history_count < 0:
        raise ValueError("history_count は 0 以上である必要があります")
    if keep_count < 1:
        raise ValueError("keep_count は 1 以上である必要があります")
    # 超えた分だけを削る件数とし、超えていなければ 0 にする
    return max(0, history_count - keep_count)
