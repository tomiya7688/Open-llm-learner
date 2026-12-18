# 判断: 純粋関数。副作用なし。


# {"責務":"チェックポイントの保存間隔が総ステップ内に収まるかを検査する","処理":"両引数の型を確認し、保存間隔が総ステップ以下なら ok、超えたら problems に理由を入れる","引数":"interval: 保存間隔（int 1 以上、ステップ）。total_steps: 総ステップ（int 1 以上）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"bool・非 int は TypeError。1 未満は ValueError"}
def neo_checkpoint_interval_check(interval: int, total_steps: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    for name, value in (("interval", interval), ("total_steps", total_steps)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 値の範囲を確認する（どちらも 1 以上）
    if interval < 1:
        raise ValueError("interval は 1 以上で指定してください")
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上で指定してください")
    # 間隔が総ステップ以下なら保存が一度は行われる
    if interval <= total_steps:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["保存間隔が長すぎる"]}
