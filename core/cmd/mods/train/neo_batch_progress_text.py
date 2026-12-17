# 判断: 現在値は 0 以上かつ総数以下を許す（総数ちょうどは終了済みとして扱う）。範囲外は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "現在のバッチと総数を進捗の表示文字列にする", "処理": "総数が 1 以上、現在が 0 以上かつ総数以下であることを確かめ、「120/500 バッチ」の形で返す", "引数": {"current": "現在のバッチ番号。0 以上かつ total 以下の int", "total": "総バッチ数。1 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "current または total が int でない（bool を含む）", "ValueError": "total が 1 未満、または current が負か total を超える"}}
def batch_progress_text(current: int, total: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(current, bool) or not isinstance(current, int):
        raise TypeError("current は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if current < 0 or current > total:
        raise ValueError("current は 0 以上かつ total 以下である必要があります")
    return f"{current}/{total} バッチ"
