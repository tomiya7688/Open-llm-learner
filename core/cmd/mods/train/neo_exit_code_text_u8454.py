# 判断: 終了コードは 0 だけを成功とし、それ以外は値をそのまま示す。負の値（シグナル終了の表現）も範囲外扱いにせず表示する。型違い（bool を含む）は TypeError とする。


# {"責務": "終了コードを日本語の一行にする", "処理": "code が 0 なら「成功」、それ以外なら「失敗（終了コード N）」の形で返す", "引数": {"code": "終了コード。int（bool を除く）"}, "戻り値": "「成功」または「失敗（終了コード N）」の文字列", "エラー": {"TypeError": "code が int でない、または bool"}}
def neo_exit_code_text_u8454(code: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(code, bool) or not isinstance(code, int):
        raise TypeError("code は int で指定してください")
    # 0 のみ成功とし、それ以外は終了コードを併記する
    if code == 0:
        return "成功"
    return f"失敗（終了コード {code}）"
