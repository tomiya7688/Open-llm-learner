"""format_date_ja を params 形式の操作として呼び出す薄い接続層。

外部へのアクセスや状態の変更は行わない。
"""

from date_format_ja import format_date_ja

# 操作の名前。呼び出し側はこの値で操作を選ぶ。
OP_NAME = "utility_date_format_ja_op"

# {"責務": "params の年月日を format_date_ja に渡し、結果を text キーの辞書で返す", "処理": "params の型を確かめ、year・month・day の有無を検査してから format_date_ja を呼ぶ", "引数": "params(dict, キー year・month・day を含む)", "戻り値": "dict（{\"text\": 日本語表記の str}）", "フィールド": "なし", "副作用": "なし", "エラー": "params が dict でなければ TypeError、必須キーが欠けていれば ValueError、日付の不正は format_date_ja の ValueError をそのまま伝える", "補足": "params は変更せず、読むだけにする"}
def run(params: dict) -> dict:
    # 辞書以外は受け付けない。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーの欠落を先に検査する。
    for key in ("year", "month", "day"):
        if key not in params:
            raise ValueError(f"{key} は必須です")

    # 値の型や範囲の検査は format_date_ja に任せる。
    text = format_date_ja(params["year"], params["month"], params["day"])
    return {"text": text}
