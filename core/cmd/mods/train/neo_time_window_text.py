# 判断: 開始と終了は 0〜23 の int に限り、bool・小数・文字列は TypeError、範囲外は ValueError にする
# 判断: 開始と終了が同じ時（例: 21 と 21）は、24 時間枠の全体ではなく「21:00〜21:00」の形をそのまま受け入れる
# 判断: 分は 00 固定で、開始・終了の時だけを 2 桁の 0 埋めにし、日付をまたぐかどうかは判定せず文字列にだけ使う
# Neo の実行枠（開始時と終了時）を「21:00〜07:00」の形の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。


# {"責務":{"_check_hour":"時の引数の型と範囲を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","0 未満か 23 より大きければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる時の値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が 0〜23 の範囲外の時"},
#  "補足":["window_text の開始時と終了時の確認に使う"]}
def _check_hour(name: str, value) -> None:
    # bool は int の一種だが、時刻としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < 0 or value > 23:
        raise ValueError(name + " は 0〜23 の範囲で指定してください")


# {"責務":{"window_text":"実行枠の開始時と終了時から「21:00〜07:00」の形の文字列を作る"},
#  "処理":["start_hour と end_hour の型と範囲を確かめる","時を 2 桁の 0 埋めにし、分は 00 固定にする","「開始〜終了」の形の文字列を組み立てる"],
#  "引数":{"start_hour":"実行枠の開始時（0〜23 の int）","end_hour":"実行枠の終了時（0〜23 の int。開始と同じ値も可）"},
#  "戻り値":"「21:00〜07:00」の形の文字列（区切りは全角の波ダッシュ、改行なし）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"start_hour か end_hour が int でない（bool を含む）時","ValueError":"start_hour か end_hour が 0〜23 の範囲外の時"},
#  "補足":["開始と終了が同じ時は「21:00〜21:00」になる"]}
def window_text(start_hour: int, end_hour: int) -> str:
    _check_hour("start_hour", start_hour)
    _check_hour("end_hour", end_hour)

    # 時だけを 2 桁の 0 埋めにし、分は 00 固定で組み立てる
    return f"{start_hour:02d}:00〜{end_hour:02d}:00"
