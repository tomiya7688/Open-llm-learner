# 判断: 曜日は 0 が月曜、6 が日曜の int だけを受け付ける。範囲外は ValueError、型違い（list 以外や bool を含む）は TypeError とする。重複は除き、表示は曜日順にする。
_WEEKDAY_NAMES = ["月", "火", "水", "木", "金", "土", "日"]


# {"責務": "曜日の集合を日本語の表示にする", "処理": "要素の型と範囲を確認し、重複を除いて曜日順に並べ、「月・火・水」の形に連結する。空の集合は「毎日なし」を返す", "引数": {"days": "曜日の int のリスト。0 が月曜、6 が日曜。空も可"}, "戻り値": "曜日の表示文字列（例: 月・火・水）、または「毎日なし」", "エラー": {"TypeError": "days が list でない、または要素が int でない（bool を含む）", "ValueError": "要素が 0〜6 の範囲外"}}
def neo_weekday_mask_text(days: list) -> str:
    # 型を先に確認する（list 以外や要素の型違いは拒否する）
    if not isinstance(days, list):
        raise TypeError("days は list で指定してください")
    for day in days:
        if isinstance(day, bool) or not isinstance(day, int):
            raise TypeError("曜日は int で指定してください")
    # 範囲を確認する
    for day in days:
        if day < 0 or day > 6:
            raise ValueError("曜日は 0〜6 である必要があります")
    # 空の集合は毎日ではなく「なし」を表す
    if not days:
        return "毎日なし"
    # 重複を除いて曜日順に並べ、名前を連結する
    unique_days = sorted(set(days))
    return "・".join(_WEEKDAY_NAMES[day] for day in unique_days)
