# 判断: 6 桁未満のステップ番号は 0 埋めで 6 桁にし、6 桁を超える値は桁を増やしてそのまま表す。負は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "ステップ番号からチェックポイント名を作る", "処理": "step を 6 桁にゼロ埋めし、「ckpt-」の後ろに付ける", "引数": {"step": "ステップ番号（int）。0 以上"}, "戻り値": "例 ckpt-000120 の形の文字列", "エラー": {"TypeError": "step が int でない（bool を含む）", "ValueError": "step が負"}}
def checkpoint_name_text(step: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    if step < 0:
        raise ValueError("step は 0 以上である必要があります")
    # 6 桁のゼロ埋めで名前を作る
    return f"ckpt-{step:06d}"
