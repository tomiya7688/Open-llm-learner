from dedupe_check import find_duplicates

# この操作を識別する名前（業務の操作名と一致させる）
OP_NAME = "utility_dedupe_check_op"


# {"責務": "パラメータ辞書から find_duplicates を呼び出し、重複の結果を辞書で返す", "処理": "params が dict か検査し、texts が無ければ ValueError、threshold があれば渡す", "引数": "params: texts（文字列の列、必須）と threshold（任意の数）を含む dict", "戻り値": "{\"duplicates\": find_duplicates の結果の list}", "フィールド": "なし", "副作用": "なし（params は変更しない）", "エラー": "params が dict でなければ TypeError、texts が無ければ ValueError", "補足": "threshold が無い時は find_duplicates の既定値を使う"}
def run(params: dict) -> dict:
    # 入力が辞書でない時は、キーを探せないので型のエラーにする
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # texts は必須。無ければ値の無い入力として拒否する
    if "texts" not in params:
        raise ValueError("params に texts がありません")
    kwargs = {"texts": params["texts"]}
    # threshold は指定された時だけ渡し、無い時は既定値に任せる
    if "threshold" in params:
        kwargs["threshold"] = params["threshold"]
    # 元の params は読むだけにし、呼び出し用の新しい引数で処理する
    return {"duplicates": find_duplicates(**kwargs)}
