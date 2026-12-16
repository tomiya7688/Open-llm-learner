# 巣枠の数（U4821）。巣箱の段数と一段の枠数から、枠の総数を返す純粋な関数。
# 判断の記録（設計書に無い値を仮に決めた点）:
#   - 段数と枠数は整数だけを受け付ける。小数や真偽値は型の誤りとして ValueError にする。
#   - 段数・枠数は 1 以上を要求する。0 の巣箱は想定しないため拒否する。
# {"責務":{"module":"巣箱の段数と一段の枠数から枠の総数を計算する"}}


# 整数の引数を検査し、1 以上でなければ ValueError を送出する。
# {"責務":{"_require_positive_int":"整数かつ 1 以上の引数だけを通す"},"処理":"bool を除外し int 型と値の範囲を調べる","引数":{"value":"検査する値","name":"エラー文に出す引数名"},"戻り値":"なし（不正なら例外）","エラー":"ValueError","副作用":"なし"}
def _require_positive_int(value, name):
    # 真偽値は int の仲間だが、枠数の意味を持たないので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value <= 0:
        raise ValueError(f"{name} は 1 以上で指定してください")


# 段数に一段の枠数を掛け、巣枠の総数を返す。
# {"責務":{"hive_frame_count":"巣箱の段数と一段の枠数から枠の総数を求める"},"処理":"両引数を検査してから積を返す","引数":{"stories":"巣箱の段数（整数、1 以上）","frames_per_story":"一段の枠数（整数、1 以上）"},"戻り値":"枠の総数（整数）","エラー":"段数または枠数が整数でない、または 0 以下なら ValueError","副作用":"なし"}
def hive_frame_count(stories, frames_per_story):
    # 段数を先に検査し、誤りの場所が分かるようにする
    _require_positive_int(stories, "段数")
    _require_positive_int(frames_per_story, "枠数")
    return stories * frames_per_story
