# 判断: 負のステップは仕様外のため ValueError とする。bool は int として扱わず TypeError にする。


# {"責務": "最良のステップ番号を日本語の表示にする", "処理": "step を「最良: ステップ N」の形の文字列にする", "引数": {"step": "最良のステップ番号（int。0 以上）"}, "戻り値": "例 最良: ステップ 120 の形の文字列", "エラー": {"TypeError": "step が int でない（bool を含む）", "ValueError": "step が負"}}
def neo_best_step_label(step: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(step, bool) or not isinstance(step, int):
        raise TypeError("step は int で指定してください")
    # 範囲を確認する
    if step < 0:
        raise ValueError("step は 0 以上である必要があります")
    return f"最良: ステップ {step}"
