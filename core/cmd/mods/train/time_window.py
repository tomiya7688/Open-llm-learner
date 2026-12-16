# 時間帯の判定と指定の読み取り（U3714）。純粋な関数のみで、時計の読み取りや通信はしない。
import re

# "HH:MM-HH:MM" の形（時は 2 桁、分は 2 桁）
_WINDOW_PATTERN = re.compile(r"([0-9]{2}):([0-9]{2})-([0-9]{2}):([0-9]{2})")


# {"責務":{"_check_hour":"時が 0〜23 の int であることを確かめる"},
#  "処理":["bool でないか確かめる","int か確かめる","0〜23 の範囲か確かめる"],
#  "引数":{"value":"確かめる時","label":"エラー文に出す項目名"},"戻り値":{"value":"確かめた時"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"int でない、bool、または 0〜23 の範囲外"}}
def _check_hour(value, label):
    # bool は int の一種だが、時としては受け付けない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} は int である必要があります")
    # 時は 0〜23 の範囲でなければならない
    if not 0 <= value <= 23:
        raise ValueError(f"{label} は 0〜23 の範囲である必要があります")
    return value


# {"責務":{"in_window":"指定の時が、開始の時から終了の時までの時間帯に入るかを判定する（終了の時は含まない）"},
#  "処理":["時・開始・終了を確かめる","開始が終了より小さければ、開始 <= 時 < 終了で判定する",
#          "開始が終了より大きければ（真夜中をまたぐ）、時 >= 開始 または 時 < 終了で判定する"],
#  "引数":{"hour":"判定する時（0〜23 の int）","start":"開始の時（0〜23）","end":"終了の時（0〜23、この時は含まない）"},
#  "戻り値":{"inside":"時間帯に入る時は True、入らない時は False"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"時が範囲外・int でない、または開始と終了が同じ"},
#  "補足":["開始 22・終了 6 は 22 時から翌 6 時の前まで（6 時ちょうどは含まない）"]}
def in_window(hour, start, end):
    hour = _check_hour(hour, "hour")
    start = _check_hour(start, "start")
    end = _check_hour(end, "end")
    # 開始と終了が同じでは時間帯の長さが決まらないので拒否する
    if start == end:
        raise ValueError("start と end は同じにできません")
    # 真夜中をまたがない通常の時間帯
    if start < end:
        return start <= hour < end
    # 真夜中をまたぐ時間帯（例: 22 時から 6 時）
    return hour >= start or hour < end


# {"責務":{"parse_window":"\"HH:MM-HH:MM\" の文字列を開始の時と終了の時に分けて返す（分は :00 のみ受け付ける）"},
#  "処理":["文字列か確かめる","正規表現で形を確かめる","分が 00 か確かめる","時が 0〜23 か確かめる",
#          "開始と終了が同じでないか確かめる","開始の時と終了の時を返す"],
#  "引数":{"text":"時間帯の文字列（例: \"22:00-06:00\"）"},
#  "戻り値":{"window":"(開始の時, 終了の時) の tuple（int）"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"str でない、形が違う、分が 00 でない、時が範囲外、開始と終了が同じ"},
#  "補足":["分は時の単位でしか扱えないため、:30 などは拒否する"]}
def parse_window(text):
    # 文字列でなければ形を読めない
    if not isinstance(text, str):
        raise ValueError("text は str である必要があります")
    match = _WINDOW_PATTERN.fullmatch(text.strip())
    # HH:MM-HH:MM の形に合わない時は拒否する
    if match is None:
        raise ValueError("時間帯は HH:MM-HH:MM の形で指定してください")
    start_hour, start_min, end_hour, end_min = (int(part) for part in match.groups())
    # 分は時の単位でしか扱えないので :00 のみ受け付ける
    if start_min != 0 or end_min != 0:
        raise ValueError("分は 00 のみ指定できます")
    start = _check_hour(start_hour, "開始の時")
    end = _check_hour(end_hour, "終了の時")
    # 開始と終了が同じでは時間帯の長さが決まらないので拒否する
    if start == end:
        raise ValueError("開始と終了は同じにできません")
    return (start, end)
