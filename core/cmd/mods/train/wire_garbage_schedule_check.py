"""ごみの収集日の並べ方（garbage_schedule.collection_dates）を、パラメータ辞書から呼び出す薄い配線モジュール。

計算は garbage_schedule に任せ、ここでは入力の形（dict・キーの有無・型）の検査と呼び出しだけを行う。
標準ライブラリと garbage_schedule のみに依存する。
"""

from garbage_schedule import collection_dates


# 配線された処理の識別名。
OP_NAME = "utility_garbage_schedule_op"

# 必須のキー。欠けていれば ValueError にする。
_REQUIRED_KEYS = ("start", "days_of_week", "until")


# {"責務":"パラメータ辞書を受け取り、collection_dates の結果を dates キーに入れて返す",
#  "処理":["params が dict か確認する","必須キー（start, days_of_week, until）の有無を検査する","start と until が文字列、days_of_week が list かを確かめる","collection_dates を params の値で呼ぶ","結果を {\"dates\": 結果} で返す"],
#  "引数":{"params":"dict。キー start（開始日 YYYY-MM-DD）、days_of_week（収集する曜日の list。月曜=0〜日曜=6）、until（終了日 YYYY-MM-DD）を含む"},
#  "戻り値":"{\"dates\": collection_dates の戻り値} の dict",
#  "副作用":"なし。params を変更しない",
#  "エラー":{"TypeError":"params が dict でない場合","ValueError":"必須キーが無い場合、または型が違う場合。日付や曜日の値の不正は collection_dates の ValueError をそのまま伝える"},
#  "補足":["値の検証は collection_dates に任せ、ここでは形（dict・キーの有無・型）だけを確かめる"]}
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーが揃っているかを確かめる。
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("params に必要なキーがありません: " + ", ".join(missing))

    # 文字列の項目（開始日・終了日）の型を確かめる。
    for key in ("start", "until"):
        if not isinstance(params[key], str):
            raise ValueError(key + " は文字列（YYYY-MM-DD）で指定してください")

    # 曜日の一覧の型を確かめる。中身の検査は collection_dates に任せる。
    if not isinstance(params["days_of_week"], list):
        raise ValueError("days_of_week は list（月曜=0〜日曜=6）で指定してください")

    # params の値をそのまま渡し、結果を dates に入れて返す。params 自体は書き換えない。
    result = collection_dates(params["start"], params["days_of_week"], params["until"])
    return {"dates": result}
