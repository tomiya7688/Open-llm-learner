# 判断: 純粋関数。副作用なし。


# {"責務":"最初の応答までの時間が 0 以上 120000 ミリ秒以下かを検査する","処理":"型と負の値を検査し、範囲内なら ok、上限を超えたら problems に理由を入れて返す","引数":{"ms":"最初の応答までの時間（int、ミリ秒）"},"戻り値":"{ok: bool, problems: [str]}","エラー":{"TypeError":"ms が int でない（bool を含む）","ValueError":"ms が負"},"副作用":"なし"}
def neo_chat_ttft_ms_check(ms: int) -> dict:
    # bool は int の一種なので先に拒否する
    if isinstance(ms, bool) or not isinstance(ms, int):
        raise TypeError("ms は int で指定してください")
    # 時間は負にならないため、負は仕様外として弾く
    if ms < 0:
        raise ValueError("ms は 0 以上である必要があります")
    # 境界値 120000 ミリ秒（120 秒）は ok とする
    if ms <= 120000:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["最初の応答までの時間が上限を超えています"]}
