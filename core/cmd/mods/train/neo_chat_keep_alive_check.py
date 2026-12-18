# 判断: 純粋関数。副作用なし。


# {"責務":"保持の秒が上限以下かを検査する","処理":"両方の型と範囲を確かめ、保持の秒が上限を超えたら「保持が長すぎる」を問題に積む","引数":"sec: 保持の秒（int、0 以上）。limit: 上限の秒（int、0 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"int 以外や bool は TypeError、負の値は ValueError"}
def neo_chat_keep_alive_check(sec: int, limit: int) -> dict:
    # bool は int として扱わず、両方とも型エラーにする
    for name, value in (("sec", sec), ("limit", limit)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
        if value < 0:
            raise ValueError(f"{name} は 0 以上で指定してください")
    problems = []
    # 上限ちょうどは許容し、超えた時だけ問題にする
    if sec > limit:
        problems.append("保持が長すぎる")
    return {"ok": not problems, "problems": problems}
