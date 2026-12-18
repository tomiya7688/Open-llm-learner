# 判断: 純粋関数。副作用なし。


# {"責務": "チェックポイントの保存頻度を表示用の文字列にする", "処理": "frequency_steps が 1 以上の int なら「N ステップごとに保存」の形にして返す", "引数": {"frequency_steps": "保存の頻度（ステップ数）。1 以上の int（bool は不可）"}, "戻り値": "「N ステップごとに保存」の形の文字列", "エラー": {"TypeError": "frequency_steps が int でない（bool を含む）", "ValueError": "frequency_steps が 1 未満"}}
def neo_checkpoint_frequency_label(frequency_steps: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(frequency_steps, bool) or not isinstance(frequency_steps, int):
        raise TypeError("frequency_steps は int で指定してください")
    # 下限 1 を確認する
    if frequency_steps < 1:
        raise ValueError("frequency_steps は 1 以上である必要があります")
    return f"{frequency_steps} ステップごとに保存"
