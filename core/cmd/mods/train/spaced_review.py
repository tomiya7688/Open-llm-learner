# 反復練習の日程（U3102）。直前の間隔・正答の有無・連続正答数から、次の間隔と連続数を決める純粋関数。外部通信はしない。
# {"責務":{"module":"反復練習の次の間隔と連続正答数を決める"},
#  "処理":["next_review で入力を検査する","誤答なら間隔 1 日・連続 0 に戻す","正答なら連続数を一つ増やし、段階に応じた間隔を決める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

import math


# {"責務":{"next_review":"直前の間隔・正答・連続正答数から、次の復習の間隔（日）と新しい連続正答数を返す"},
#  "処理":["prev_interval・correct・streak を検査する","誤答なら間隔 1 日、連続 0 を返す","正答なら連続数を 1 増やし、1 日・3 日・直前の間隔の 2.5 倍（切り上げ、最低 1 日）を返す"],
#  "引数":{"prev_interval":"直前の間隔（日）。初回は 0、それ以外は 1 以上の整数","correct":"正答なら True、誤答なら False","streak":"今日までの連続正答数（0 以上の整数）"},
#  "戻り値":{"result":"{\"interval_days\": 次の間隔（整数）, \"streak\": 新しい連続正答数（整数）}"},
#  "エラー":{"ValueError":"prev_interval が int でない・bool・0 未満、correct が bool でない、streak が int でない・bool・0 未満の時"},
#  "補足":["直前の間隔の 2.5 倍の切り上げは浮動小数を使わず整数の式（(n*5+1)//2）で求める。ceil(n*2.5) と同じ値になる"]}
def next_review(prev_interval, correct, streak):
    # 直前の間隔を検査する（bool は int の一種なので先に除く）
    if isinstance(prev_interval, bool) or not isinstance(prev_interval, int):
        raise ValueError("prev_interval は整数にしてください")
    if prev_interval < 0:
        raise ValueError("prev_interval は 0 以上にしてください")
    # 正答の有無を検査する
    if not isinstance(correct, bool):
        raise ValueError("correct は真偽値にしてください")
    # 連続正答数を検査する
    if isinstance(streak, bool) or not isinstance(streak, int):
        raise ValueError("streak は整数にしてください")
    if streak < 0:
        raise ValueError("streak は 0 以上にしてください")

    # 誤答なら間隔を 1 日に戻し、連続数も 0 にする
    if not correct:
        return {"interval_days": 1, "streak": 0}

    # 正答なら連続数を一つ増やす
    new_streak = streak + 1
    # 段階に応じた間隔を決める
    if new_streak == 1:
        interval = 1
    elif new_streak == 2:
        interval = 3
    else:
        # 直前の間隔の 2.5 倍を切り上げる。整数の式にして大きな値でも誤差を出さない
        interval = max(1, (prev_interval * 5 + 1) // 2)
    return {"interval_days": interval, "streak": new_streak}
