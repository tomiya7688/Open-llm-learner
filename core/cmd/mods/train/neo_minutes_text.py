# 分数（int、0 以上）を「2時間5分」の形の日本語の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 負の値は ValueError、bool と int 以外は TypeError にし、時間が 0 の時だけ時の部分を省く（分は 0 でも出す。例: 120 は「2時間0分」）

# {"責務":{"minutes_text":"分数を「2時間5分」の形の日本語の文字列にする"},
#  "処理":["minutes が bool でない int か確かめ、違えば TypeError にする","0 未満なら ValueError にする","60 で割って時と分に分ける","時が 0 でなければ「N時間」を付け、分は「N分」を必ず付ける"],
#  "引数":{"minutes":"分数（0 以上の int）"},
#  "戻り値":"日本語の文字列（例: 2時間5分、5分、0分）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"int でない時（bool を含む）","ValueError":"負の値の時"},
#  "補足":["時が 0 の時は時の部分を省く（例: 5 は「5分」）"]}
def minutes_text(minutes: int) -> str:
    # bool は int の一種だが、分数としては不正なので除く
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise TypeError("minutes は整数で指定してください")
    if minutes < 0:
        raise ValueError("minutes は 0 以上で指定してください")
    # 時と分に分ける（60 分で 1 時間）
    hours, rest = divmod(minutes, 60)
    text = ""
    # 時間が 0 の時は時の部分を省く
    if hours != 0:
        text += str(hours) + "時間"
    return text + str(rest) + "分"
