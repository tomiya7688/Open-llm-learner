# 判断: 分数の検査（型・負の値）は既存の neo_minutes_text.minutes_text に任せ、その例外をそのまま伝える。0 分は「残り約 0分」になる。
# 残り時間の表示関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリと neo_minutes_text のみ。

from neo_minutes_text import minutes_text


# {"責務":"残り時間の分数を「残り約 2時間5分」の形の日本語の文字列にする","処理":["neo_minutes_text.minutes_text で「2時間5分」の形の文字列を作る（型と値の検査もここで行われる）","「残り約 」の後ろに作った文字列を付けて返す"],"引数":{"minutes":"残り時間の分数（0 以上の int）"},"戻り値":"「残り約 」と時間の文字列を連ねた日本語の文字列（例: 残り約 2時間5分、残り約 5分）","副作用":"なし","エラー":{"TypeError":"int でない時（bool を含む）。neo_minutes_text.minutes_text が投げる","ValueError":"負の値の時。neo_minutes_text.minutes_text が投げる"}}
def time_left_line(minutes: int) -> str:
    # 分数の表示は既存の関数に任せる（不正な値はそこで例外になる）
    return "残り約 " + minutes_text(minutes)
