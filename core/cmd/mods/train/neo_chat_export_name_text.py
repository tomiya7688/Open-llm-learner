# 判断: 純粋関数。副作用なし。
# 第十七陣（U9083）の会話の書き出し名。「名前_日付」の文字を作る。
# {"責務":{"module":"会話の書き出し名を名前と日付から作る"}}

import datetime
import re

_DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}")


# {"責務":"会話の書き出し名を名前と日付から作る","処理":["名前が空でない str か確かめる","日付が YYYY-MM-DD で実在するか確かめる","「名前_日付」を返す"],"引数":{"name":"会話の書き出し名（str、空でない）","date":"日付（str、YYYY-MM-DD）"},"戻り値":"書き出し名（str）","エラー":"型が違う時は TypeError。形式が違う、空の名前、存在しない日付の時は ValueError"}
def neo_chat_export_name_text(name, date):
    # 型が違う値は推測せず TypeError で拒否する
    if type(name) is not str or type(date) is not str:
        raise TypeError("name と date は str で指定してください")
    if name.strip() == "":
        raise ValueError("書き出し名は空にできません")
    # 形式と実在を確かめる（2 月 30 日などは fromisoformat が ValueError を出す）
    if not _DATE_PATTERN.fullmatch(date):
        raise ValueError("日付は YYYY-MM-DD で指定してください")
    datetime.date.fromisoformat(date)
    return name + "_" + date
