# 判断: チェックポイント名は「ckpt-」に 6 桁ゼロ埋めのステップ番号を続ける形にする。6 桁を超えた場合は桁を削らず、そのまま全桁を出す。


# {"責務": "ステップ番号からチェックポイント名の文字列を作る", "処理": "ステップ番号を 6 桁にゼロ埋めし、「ckpt-」を前に付ける", "引数": {"step": "ステップ番号。0 以上の int"}, "戻り値": "例: ckpt-000123 の形式の文字列", "エラー": {"TypeError": "step が int でない（bool を含む）", "ValueError": "step が負"}}
def neo_ckpt_name_text(step: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    # 負の番号は名前にできないので拒否する
    if step < 0:
        raise ValueError("step は 0 以上である必要があります")
    # 6 桁ゼロ埋めで名前を組み立てる
    return f"ckpt-{step:06d}"
