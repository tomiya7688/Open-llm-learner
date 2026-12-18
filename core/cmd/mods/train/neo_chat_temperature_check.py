# 判断: 純粋関数。副作用なし。
# 温度が 0.0 から 2.0 の範囲かを確かめ、外れていれば問題の文言を返す（U9170）。外部への通信・保存は行わない。
# {"責務":"温度が 0.0 から 2.0 の範囲（両端含む）かを確かめ、外れたら問題を並べる","処理":"温度の型と NaN を検査し、範囲内なら ok、範囲外なら「温度が範囲外」を problems に入れる","引数":"value は温度（float）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"value が float でない（bool や int を含む）時は TypeError。NaN の時は ValueError"}
def neo_chat_temperature_check(value: float) -> dict:
    # 型を先に確認する（int や bool は float として扱わない）
    if not isinstance(value, float):
        raise TypeError("value は float で指定してください")
    # NaN は範囲の比較ができないので拒否する
    if value != value:
        raise ValueError("NaN は指定できません")
    # 両端を含む範囲内なら ok、外れたら問題を一つ入れる
    if 0.0 <= value <= 2.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["温度が範囲外"]}
