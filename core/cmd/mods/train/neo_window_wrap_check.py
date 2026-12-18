# 判断: 純粋関数。副作用なし。

# {"責務":"夜をまたぐ時間帯の窓（開始が終了より大きい）に現在の時が入るかを判定する","処理":"開始が終了より大きい時だけ、現在の時が開始以上か終了未満かを見る。開始が終了以下なら夜をまたぐ窓ではないと返す","引数":"start: 開始の時（int 0〜23）、end: 終了の時（int 0〜23）、now: 現在の時（int 0〜23）","戻り値":"キー ok（bool）と problems（str のリスト）を持つ辞書","エラー":"型が違えば TypeError、範囲外は ValueError","副作用":"なし"}
def neo_window_wrap_check(start, end, now):
    # 各引数の型と範囲を先に検査する
    _require_hour(start, "start")
    _require_hour(end, "end")
    _require_hour(now, "now")
    if start <= end:
        # 夜をまたがない窓はこの関数の対象外
        return {"ok": False, "problems": ["夜をまたぐ窓ではない"]}
    if now >= start or now < end:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["学習の時間帯の外"]}


def _require_hour(value, name):
    # bool は int として扱わず TypeError にする
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")
    if not 0 <= value <= 23:
        raise ValueError(f"{name} は 0〜23 の範囲で指定してください")
