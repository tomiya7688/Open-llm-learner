# 判断: 入力を埋め込む場所を示す "{input}" が 1 回以上あれば合格とする。str 以外は TypeError とする。


# {"責務": "プロンプトテンプレートに入力の差し込み位置があるかを検査する", "処理": "テンプレート中に \"{input}\" が 1 回以上あれば合格。なければ不合格にする", "引数": {"template": "プロンプトテンプレート（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list} の辞書", "エラー": {"TypeError": "template が str でない"}}
def neo_prompt_template_check(template: str) -> dict:
    # 型を先に確認する
    if not isinstance(template, str):
        raise TypeError("template は str で指定してください")
    # 差し込み位置の有無を確認する
    if "{input}" in template:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["{input} がない"]}
