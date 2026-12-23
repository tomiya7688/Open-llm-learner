# リマインダーの予定を ICS の文字列にする（ics_export.to_ics）を、呼び出し側の規格（dict で受けて dict で返す）に合わせて包む薄い層（utility_ics_export_op）。
# {"責務":{"module":"ics_export.to_ics を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が dict でなければ TypeError にする","items（一覧）と now（文字列）の有無と型を検査する","now を YYYY-MM-DDTHH:MM:SS として datetime に直す","to_ics を呼び、戻り値を {\"ics\": 文字列} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"items・now が無い時、型が合わない時、now の形式が違う時、または to_ics が予定の誤りを検出した時"}}
import datetime

import ics_export

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_ics_export_op"

# now の文字列の形式（reminder と同じ、タイムゾーンなしで秒まで）
_TIME_FORMAT = "%Y-%m-%dT%H:%M:%S"


# {"責務":"params から予定の一覧と今の時刻を取り出し、型と形式を検査する","処理":["items が無ければ ValueError にする","items が一覧でなければ ValueError にする","now が無ければ ValueError にする","now が文字列でなければ ValueError にする","now を YYYY-MM-DDTHH:MM:SS として解析し、解析できなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"tuple","内容":"(items, now の datetime)"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、型が合わない時、または now の形式が違う時"}}
def _read_args(params: dict):
    # 予定の一覧は list にする（中身の検査は to_ics に任せる）
    if "items" not in params:
        raise ValueError("必須のキーがありません: items")
    items = params["items"]
    if not isinstance(items, list):
        raise ValueError("items は一覧（at と text を持つ予定）で指定してください")
    # 今の時刻は文字列で受けて datetime にする
    if "now" not in params:
        raise ValueError("必須のキーがありません: now")
    now_text = params["now"]
    if not isinstance(now_text, str):
        raise ValueError("now は文字列（YYYY-MM-DDTHH:MM:SS）で指定してください")
    try:
        now = datetime.datetime.strptime(now_text, _TIME_FORMAT)
    except ValueError as error:
        raise ValueError("now は YYYY-MM-DDTHH:MM:SS の形式で指定してください") from error
    return items, now


# {"責務":"予定の一覧を ICS の文字列にする操作を、規格（dict の入出力）で行う","処理":["params が dict でなければ TypeError にする","_read_args で items と now を検査して取り出す","to_ics を呼び、結果を {\"ics\": 文字列} に包む"],"引数":{"params":"items（予定の一覧）と now（YYYY-MM-DDTHH:MM:SS）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"ics\": VCALENDAR の文字列}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"検査で誤りと判定した時、または to_ics が予定の誤りを検出した時"}}
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    items, now = _read_args(params)
    # 文字列への変換は ics_export に任せる
    return {"ics": ics_export.to_ics(items, now)}
