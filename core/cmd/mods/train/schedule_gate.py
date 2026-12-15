# 時間帯に合わせて学習を動かすか止めるかを決める純粋な判定（U3721）。時計の読み取りや通信はしない。
import time_window


# {"責務":{"action_for":"現在の時と時間帯、学習の実行状態から、学習を開始・停止・維持のどれにするかを返す"},
#  "処理":["running が bool か確かめる","time_window.in_window で時が時間帯に入るか判定する",
#          "時間帯に入り未実行なら run、時間帯外で実行中なら pause、それ以外は keep を返す"],
#  "引数":{"hour":"判定する時（0〜23 の int）","start":"時間帯の開始の時（0〜23）",
#          "end":"時間帯の終了の時（0〜23、この時は含まない）","running":"学習が今動いているなら True"},
#  "戻り値":{"action":"\"run\"（開始する）・\"pause\"（停止する）・\"keep\"（変えない）のいずれか"},
#  "副作用":{"対象":"なし"},
#  "エラー":{"ValueError":"時・開始・終了が範囲外か int でない、開始と終了が同じ、running が bool でない"},
#  "補足":["停止は途中保存の後に呼び出し側が行う", "time_window.in_window の規則（終了の時は含まない）に従う"]}
def action_for(hour, start, end, running):
    # 実行状態は bool でなければ判定できない
    if not isinstance(running, bool):
        raise ValueError("running は bool である必要があります")
    # 時間帯に入るかどうかは time_window の判定をそのまま使う（範囲外なら ValueError）
    inside = time_window.in_window(hour, start, end)
    # 時間帯に入っていて止まっている時だけ開始する
    if inside and not running:
        return "run"
    # 時間帯の外で動いている時だけ停止する
    if not inside and running:
        return "pause"
    # 状態がすでに望ましい時は何もしない
    return "keep"
