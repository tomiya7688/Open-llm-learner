# 判断: 題名は str のみ受け付け、bool や数値は TypeError とする。長さは文字数（コードポイント数）で数え、1 文字以上 80 文字以下を正常とする。


# {"責務": "会話の題名が長さの範囲内かを検査する", "処理": "題名の文字数が 1 以上 80 以下なら ok を返し、外れていれば問題を一つ返す", "引数": {"title": "会話の題名（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の検査結果", "エラー": {"TypeError": "title が str でない"}}
def session_title_check(title: str) -> dict:
    # 型を先に確認する
    if not isinstance(title, str):
        raise TypeError("title は str で指定してください")
    # 文字数が範囲内かを確認する
    if 1 <= len(title) <= 80:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["題名の長さが範囲外"]}
