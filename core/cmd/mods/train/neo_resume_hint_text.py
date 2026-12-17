# 判断: 再開できる件数は 0 以上の int だけを受け付ける。負は ValueError、型違い（bool を含む）は TypeError とする。0 件は専用の文言にする。


# {"責務": "再開可能なチェックポイントの件数を案内文にする", "処理": "件数が 0 なら「再開できる位置がありません」、1 以上なら「N 件から再開できます」の形の文字列を返す", "引数": {"count": "再開可能なチェックポイントの件数。0 以上の int"}, "戻り値": "案内の一行文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_resume_hint_text(count: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の件数は受け付けない
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 0 件のときは再開できる位置がないことを示す
    if count == 0:
        return "再開できる位置がありません"
    return f"{count} 件から再開できます"
