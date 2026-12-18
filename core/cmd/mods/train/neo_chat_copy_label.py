# 判断: 純粋関数。副作用なし。


# {"責務":"コピーの対象を表示用の名前にする","処理":"message・code・table を「発言」「コード」「表」に写す","引数":"target はコピーの対象（str、message・code・table のどれか）","戻り値":"表示用の名前（str）","エラー":"str 以外は TypeError、対象に無い値は ValueError"}
def neo_chat_copy_label(target: str) -> str:
    # 対象の名前は表の対応表だけで決め、他の値は受け付けない
    if not isinstance(target, str):
        raise TypeError("target は str で指定してください")
    labels = {"message": "発言", "code": "コード", "table": "表"}
    if target not in labels:
        raise ValueError("target は message・code・table のどれかで指定してください")
    return labels[target]
