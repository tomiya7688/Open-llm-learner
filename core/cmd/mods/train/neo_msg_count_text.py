# 判断: 発話数は int のみ受け付け、bool は数値として扱わない。0 は「発話なし」、負は ValueError、型違いは TypeError とする。


# {"責務": "会話の発話数を日本語の一行にする", "処理": "0 は「発話なし」、1 以上は「N 件の発話」の形で返す", "引数": {"count": "発話数。0 以上の int（bool 不可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def msg_count_text(count: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の件数は表示できないので拒否する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 0 件は専用の文言にする
    if count == 0:
        return "発話なし"
    return f"{count} 件の発話"
