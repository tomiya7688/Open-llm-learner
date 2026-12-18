# 判断: 純粋関数。副作用なし。
_最小速さ = 0.5
_最大速さ = 2.0


# {"責務":"読み上げの速さが許容範囲か検査する","処理":"0.5 以上 2.0 以下なら ok にし、範囲外は problems に理由を入れる","引数":"speed 読み上げの速さ（float）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"float 以外（int と bool を含む）は TypeError"}
def neo_chat_voice_speed_check(speed):
    # int は数値として自然でも仕様上 float 以外を拒否する
    if type(speed) is not float:
        raise TypeError("speed は float である必要があります")
    problems = []
    if not (_最小速さ <= speed <= _最大速さ):
        problems.append("speed は 0.5 以上 2.0 以下である必要があります")
    return {"ok": not problems, "problems": problems}
