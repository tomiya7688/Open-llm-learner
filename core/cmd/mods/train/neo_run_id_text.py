# 判断: 純粋関数。副作用なし。


# {"責務": "実行番号を run-NNNN の形の文字列にする", "処理": "run_number を 4 桁のゼロ埋めにし、\"run-\" を前に付ける（4 桁を超えたら桁のまま）", "引数": {"run_number": "実行番号。1 以上の int（bool は不可）"}, "戻り値": "「run-0001」形式の文字列", "エラー": {"TypeError": "run_number が int でない、または bool", "ValueError": "run_number が 1 未満"}}
def neo_run_id_text(run_number: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(run_number, bool) or not isinstance(run_number, int):
        raise TypeError("run_number は int で指定してください")
    # 範囲を確認する（実行番号は 1 から始まる）
    if run_number < 1:
        raise ValueError("run_number は 1 以上である必要があります")
    # 4 桁のゼロ埋めで整形する（超えた場合は桁がそのまま伸びる）
    return f"run-{run_number:04d}"
