# 判断: 割合は整数切捨てにする（仕様どおり）。完了数が総数を超えたら ValueError、総数は 1 以上を要求する。型違い（bool を含む）は TypeError とする。


# {"責務": "完了エポック数と総数を日本語の進捗の一行にする", "処理": "割合を整数切捨てで求め、「エポック 完了/総数（割合%）」の形で返す", "引数": {"done": "完了エポック数。0 以上の int", "total": "総エポック数。1 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "done または total が int でない（bool を含む）", "ValueError": "done が負、total が 1 未満、または done が total を超える"}}
def neo_epoch_progress_text_u8614(done: int, total: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(done, bool) or not isinstance(done, int):
        raise TypeError("done は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if done < 0:
        raise ValueError("done は 0 以上である必要があります")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if done > total:
        raise ValueError("done は total 以下である必要があります")
    # 割合は整数切捨てにする
    percent = done * 100 // total
    return f"エポック {done}/{total}（{percent}%）"
