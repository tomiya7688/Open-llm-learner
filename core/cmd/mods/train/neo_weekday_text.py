# 判断: 入力は「YYYY-MM-DD」の文字列だけを受け付ける。前後の空白・改行、区切りの違い、空文字は ValueError、実在しない日付（2 月 30 日など）も ValueError、str 以外は TypeError とする。
import re
from datetime import date

# 曜日名は date.weekday() の 0（月曜）から 6（日曜）の順に並べる
WEEKDAY_NAMES = ["月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "土曜日", "日曜日"]

# 形式は正規表現で厳密に確認する。fromisoformat は「20260105」のような別形式も通すため使わない
DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


# {"責務": "YYYY-MM-DD の日付文字列から日本語の曜日名を返す", "処理": "型と形式を確認し、date で実在を確かめてから weekday() を曜日名に変える", "引数": {"date_text": "YYYY-MM-DD 形式で実在する日付の文字列"}, "戻り値": "「月曜日」のような曜日名の文字列", "エラー": {"TypeError": "date_text が str でない", "ValueError": "形式が違う、または実在しない日付"}}
def weekday_text(date_text: str) -> str:
    # 型を先に確認する。None や bytes を文字列として扱わないため
    if not isinstance(date_text, str):
        raise TypeError("date_text は str で指定してください")
    # fullmatch で全体を照合する。search だと前後の余分な文字（改行や空白）を見逃すため
    if DATE_PATTERN.fullmatch(date_text) is None:
        raise ValueError("date_text は YYYY-MM-DD 形式で指定してください")
    # 年・月・日の数字部分を取り出す
    year, month, day = (int(part) for part in date_text.split("-"))
    # 2 月 30 日や 13 月などは date のコンストラクタが ValueError を出すので、そのまま伝える
    target = date(year, month, day)
    # weekday() は月曜を 0 とする整数を返すので、表の添字として使う
    return WEEKDAY_NAMES[target.weekday()]
