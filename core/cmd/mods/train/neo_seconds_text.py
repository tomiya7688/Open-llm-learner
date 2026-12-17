# 秒数（int、0 以上）を「1時間2分3秒」の形の日本語の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 負の値は ValueError、bool と int 以外は TypeError にし、時と分は 0 の部分を省き、秒は常に出す（例: 3600 は「1時間0秒」、0 は「0秒」）

# {"責務":{"seconds_text":"秒数を「1時間2分3秒」の形の日本語の文字列にする"},
#  "処理":["seconds が bool でない int か確かめ、違えば TypeError にする","0 未満なら ValueError にする","60 と 3600 で割って時・分・秒に分ける","時が 0 でなければ「N時間」、分が 0 でなければ「N分」を付ける","秒は「N秒」を必ず付ける"],
#  "引数":{"seconds":"秒数（0 以上の int）"},
#  "戻り値":"日本語の文字列（例: 1時間2分3秒、1分0秒、0秒）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"int でない時（bool を含む）","ValueError":"負の値の時"},
#  "補足":["時・分が 0 の部分は省く。秒だけは 0 でも出す（0 秒の時は「0秒」）"]}
def seconds_text(seconds: int) -> str:
    # bool は int の一種だが、秒数としては不正なので除く
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は整数で指定してください")
    if seconds < 0:
        raise ValueError("seconds は 0 以上で指定してください")
    # 時・分・秒に分ける
    minutes_total, secs = divmod(seconds, 60)
    hours, mins = divmod(minutes_total, 60)
    parts = []
    # 0 の時と分の部分は省く
    if hours != 0:
        parts.append(str(hours) + "時間")
    if mins != 0:
        parts.append(str(mins) + "分")
    # 秒は 0 でも出す
    parts.append(str(secs) + "秒")
    return "".join(parts)
