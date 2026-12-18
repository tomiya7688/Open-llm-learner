# 判断: 純粋関数。副作用なし。
import datetime
import re

# 日付の形式（YYYY-MM-DD）。桁数を固定して、前後の余計な文字を拒否する
_DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


# {"責務":"書き出しの名前に日付を付けた「名前_日付」の文字列を作る","処理":"name と date の型と形式を確かめ、名前_日付 の形にする","引数":"name は書き出しの名前（str、空でない）、date は日付（str、YYYY-MM-DD）","戻り値":"「名前_日付」の文字列","エラー":"型が違う時は TypeError。名前が空、日付の形式が違う、または存在しない日付の時は ValueError"}
def neo_chat_export_name_text_u9239(name, date):
    if not isinstance(name, str) or not isinstance(date, str):
        raise TypeError("name と date は文字列で指定してください")
    # 空白だけの名前も空として扱う
    if name.strip() == "":
        raise ValueError("name は空でない文字列で指定してください")
    # 形式（YYYY-MM-DD）を確かめてから、実在する日付かを確かめる
    if not _DATE_PATTERN.fullmatch(date):
        raise ValueError("date は YYYY-MM-DD の形式で指定してください")
    try:
        datetime.date.fromisoformat(date)
    except ValueError as error:
        raise ValueError("date は実在する日付で指定してください") from error
    return f"{name}_{date}"
