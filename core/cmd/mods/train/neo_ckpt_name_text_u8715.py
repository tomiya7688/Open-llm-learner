# 判断: 6 桁ゼロ埋めで「ckpt-000123」の形にする。6 桁を超える番号は桁数のまま表示する。負の番号と型違い（bool を含む）は例外にする。


# {"責務": "ステップ番号をチェックポイントの名前の文字列にする", "処理": "step を 6 桁のゼロ埋めで「ckpt-」の後ろに付ける。6 桁を超える場合は桁数のまま表示する", "引数": {"step": "ステップ番号。0 以上の int"}, "戻り値": "「ckpt-000123」の形式の文字列", "エラー": {"TypeError": "step が int でない（bool を含む）", "ValueError": "step が負"}}
def neo_ckpt_name_text_u8715(step: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    # 値の範囲を確認する
    if step < 0:
        raise ValueError("step は 0 以上である必要があります")
    # 6 桁未満はゼロ埋めし、6 桁を超えた場合は桁数のまま出す
    return f"ckpt-{step:06d}"
