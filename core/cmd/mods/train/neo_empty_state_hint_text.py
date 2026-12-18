# 判断: 項目数が 0 のときだけ案内文を返し、1 以上は空文字にする。負の数は ValueError、bool を含む型違いは TypeError とする。


# {"責務": "画面の項目数に応じて空の状態の案内文を決める", "処理": "count が 0 なら案内文を返し、1 以上なら空文字を返す", "引数": {"count": "画面の項目数（int）。0 以上"}, "戻り値": "案内文（str）。項目があるときは空文字", "エラー": {"TypeError": "count が int でない、または bool である", "ValueError": "count が負"}}
def neo_empty_state_hint_text(count: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 項目が無いときだけ案内を出す
    if count == 0:
        return "まだ項目がありません。最初の一件を追加してください"
    return ""
