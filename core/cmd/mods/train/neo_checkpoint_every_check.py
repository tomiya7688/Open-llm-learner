# 判断: 保存間隔と総ステップは int の 1 以上のみ受け付ける。間隔が総ステップ以下なら ok、超えたら problems に「保存間隔が長すぎる」を入れる。bool は数値として扱わず TypeError、範囲外は ValueError とする。


# {"責務": "チェックポイントの保存間隔が学習の総ステップに対して妥当かを判定する", "処理": "every が total_steps 以下なら ok、超えたら problems に「保存間隔が長すぎる」を入れて返す", "引数": {"every": "保存間隔（ステップ）。1 以上の int", "total_steps": "学習の総ステップ。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "every または total_steps が 1 未満"}}
def neo_checkpoint_every_check(every: int, total_steps: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(every, bool) or not isinstance(every, int):
        raise TypeError("every は int で指定してください")
    if isinstance(total_steps, bool) or not isinstance(total_steps, int):
        raise TypeError("total_steps は int で指定してください")
    # 範囲を確認する
    if every < 1:
        raise ValueError("every は 1 以上である必要があります")
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上である必要があります")
    # 間隔が総ステップ以下なら ok、超えたら問題を一つ入れる
    if every <= total_steps:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["保存間隔が長すぎる"]}
