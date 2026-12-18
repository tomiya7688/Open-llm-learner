# 判断: 純粋関数。副作用なし。
# {"責務":"一時停止の理由コードを画面に出す表示名に変換する","処理":"user・budget・error・none をそれぞれの表示名に対応づけて返す","引数":"reason: 一時停止の理由（str、user・budget・error・none のいずれか）","戻り値":"表示名（str）","エラー":"TypeError: reason が str でない場合。ValueError: 上の四つ以外の文字列の場合"}
def neo_agent_pause_label(reason: str) -> str:
    # 型を先に確認する
    if not isinstance(reason, str):
        raise TypeError("reason は str で指定してください")
    # 理由コードと表示名の対応
    labels = {
        "user": "ユーザー操作による停止",
        "budget": "予算の上限による停止",
        "error": "エラーによる停止",
        "none": "停止理由なし",
    }
    # 対応のない理由コードは範囲外として拒否する
    if reason not in labels:
        raise ValueError("reason は user・budget・error・none のいずれかです")
    return labels[reason]
