"""支払い期限の一覧（bill_due.due_summary）を、パラメータ辞書から呼び出す薄い配線モジュール。

計算は bill_due に任せ、ここでは入力の形（dict・キーの有無・型）の検査と呼び出しだけを行う。
標準ライブラリと bill_due のみに依存する。
"""

from bill_due import due_summary


# 配線された処理の識別名。
OP_NAME = "utility_bill_due_op"

# 必須のキー。欠けていれば ValueError にする。
_REQUIRED_KEYS = ("items", "today")


# {"責務":"パラメータ辞書を受け取り、due_summary の結果を summary キーに入れて返す",
#  "処理":["params が dict か確認する","必須キー（items, today）の有無を検査する","items が list、today が文字列かを確かめる","due_summary を params の値で呼ぶ","結果を {\"summary\": 結果} で返す"],
#  "引数":{"params":"dict。キー items（name と due を持つ項目の list）、today（今日の日付 YYYY-MM-DD）を含む"},
#  "戻り値":"{\"summary\": due_summary の戻り値} の dict（overdue・this_week・next_month・later の四つの list）",
#  "副作用":"なし。params を変更しない",
#  "エラー":{"TypeError":"params が dict でない場合","ValueError":"必須キーが無い場合、または型が違う場合。項目や日付の値の不正は due_summary の ValueError をそのまま伝える"},
#  "補足":["値の検証は due_summary に任せ、ここでは形（dict・キーの有無・型）だけを確かめる"]}
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーが揃っているかを確かめる。
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("params に必要なキーがありません: " + ", ".join(missing))

    # 項目の一覧の型を確かめる。中身の検査は due_summary に任せる。
    if not isinstance(params["items"], list):
        raise ValueError("items は list（name と due を持つ項目）で指定してください")

    # 今日の日付の型を確かめる。
    if not isinstance(params["today"], str):
        raise ValueError("today は文字列（YYYY-MM-DD）で指定してください")

    # params の値をそのまま渡し、結果を summary に入れて返す。params 自体は書き換えない。
    result = due_summary(params["items"], params["today"])
    return {"summary": result}
