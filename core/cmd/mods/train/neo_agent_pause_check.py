# 判断: 純粋関数。副作用なし。
# {"責務":"一時停止の理由コードが既知の四種類のいずれかかを判定する","処理":"reason が user・budget・error・none のいずれかなら ok、それ以外は problems に「未知の一時停止理由」を入れて返す","引数":"reason: 一時停止の理由（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"TypeError: reason が str でない場合"}
def neo_agent_pause_check(reason: str) -> dict:
    # 型を先に確認する
    if not isinstance(reason, str):
        raise TypeError("reason は str で指定してください")
    # 既知の理由コードなら ok、それ以外は問題として返す
    if reason in ("user", "budget", "error", "none"):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未知の一時停止理由"]}
