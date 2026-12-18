# 判断: 純粋関数。副作用なし。
# {"責務":"音声の長さが 0 より大きく 600 以下かを確かめ、問題の一覧を返す","処理":"型を確かめ、範囲外なら問題の文を problems に入れる","引数":"length は音声の長さ（秒、float または int）","戻り値":"{ok: 真偽, problems: 文字列の一覧} の辞書。範囲内なら ok が真","エラー":"型が違う（bool と文字列を含む）時は TypeError"}
def neo_chat_audio_length_check(length):
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(length, bool) or not isinstance(length, (int, float)):
        raise TypeError("length は数値で指定してください")
    problems = []
    # NaN は比較が偽になるため、範囲外として扱う
    if not (0 < length <= 600):
        problems.append("音声の長さは 0 より大きく 600 以下にしてください")
    return {"ok": not problems, "problems": problems}
