# 判断: 純粋関数。副作用なし。


# {"責務": "箇条書きの件数を表示文にする", "処理": "型と負の値を検査し、0 は「項目なし」、1 以上は「N 項目」にする", "引数": {"count": "箇条書きの件数（int、0 以上）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "count が int でない、または bool", "ValueError": "count が負"}}
def neo_chat_markdown_list_count_text(count: int) -> str:
    # bool は int のサブクラスなので、数値判定より前に明示的に弾く
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("件数は int で指定してください")
    # 件数は数えた結果なので負にはならない
    if count < 0:
        raise ValueError("件数は 0 以上である必要があります")
    # 0 件だけは「項目なし」と読みやすく言い換える
    if count == 0:
        return "項目なし"
    return f"{count} 項目"
