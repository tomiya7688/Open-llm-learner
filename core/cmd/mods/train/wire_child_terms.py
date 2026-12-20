import child_terms


# 処理の名前。呼び出し側が表で処理を識別するために使う。
OP_NAME = "utility_child_terms_op"


# {"責務": "子ども向けの語の検査を、パラメータ辞書から呼び出せる形で包む", "処理": "params が dict か確かめ、text を必須で取り出し、terms があれば渡して child_terms.find_child_terms を呼び、結果を found に入れて返す", "引数": "params: text（検査する本文）を必須で含む dict。terms（語の表）は任意", "戻り値": "{\"found\": find_child_terms の戻り値} の dict", "フィールド": "なし", "副作用": "なし。params は変更しない", "エラー": "params が dict でない時は TypeError。text が無い時は ValueError", "補足": "terms は無い時に渡さず、child_terms の既定の表を使わせる"}
def run(params: dict) -> dict:
    # 引数が辞書でなければ、キーを取り出せないので型エラーにする
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    # 本文は必須。無ければ検査できないので値エラーにする
    if "text" not in params:
        raise ValueError("text が必要です")
    kwargs = {"text": params["text"]}
    # 表は指定された時だけ渡し、無ければ child_terms 側の既定の表を使う
    if "terms" in params:
        kwargs["terms"] = params["terms"]
    # 元の params は書き換えず、新しい結果の辞書を返す
    return {"found": child_terms.find_child_terms(**kwargs)}
