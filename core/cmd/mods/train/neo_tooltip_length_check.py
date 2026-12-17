# 判断: ツールチップの文は 1 文字以上 120 文字以下を正とする。範囲外は ValueError ではなく {ok: false} で返す。型違いは TypeError とする。


# {"責務": "ツールチップの文の長さが表示できる範囲かを検査する", "処理": "text の型を確認し、1 文字以上 120 文字以下なら ok を返し、外れていれば問題文を添えて返す", "引数": {"text": "ツールチップの文（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "text が str でない"}}
def neo_tooltip_length_check(text: str) -> dict:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 文字数（コードポイント数）で範囲を確認する
    if 1 <= len(text) <= 120:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ツールチップの長さが範囲外"]}
