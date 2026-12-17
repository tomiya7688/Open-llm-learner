# 判断: ヘルプの項目名は 1 文字以上 40 文字以下で、改行を含まないことを正とする。範囲外や改行は ValueError ではなく {ok: false} で返す。型違いは TypeError とする。


# {"責務": "ヘルプの項目名が表示できる形かを検査する", "処理": "topic の型を確認し、1 文字以上 40 文字以下で改行を含まなければ ok を返し、外れていれば問題文を添えて返す", "引数": {"topic": "ヘルプの項目名（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "topic が str でない"}}
def neo_help_topic_check(topic: str) -> dict:
    # 型を先に確認する
    if not isinstance(topic, str):
        raise TypeError("topic は str で指定してください")
    # 長さと改行の有無を確認する
    if 1 <= len(topic) <= 40 and "\n" not in topic and "\r" not in topic:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["項目名が不正"]}
