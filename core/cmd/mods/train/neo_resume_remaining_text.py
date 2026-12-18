# 判断: 純粋関数。副作用なし。


# {"責務":"残りの step を表示用の文字列にする","処理":"型と範囲を確認し、0 なら「完了」、1 以上なら「残り N ステップ」を作る","引数":"remaining: 残りの step（int 0 以上）","戻り値":"表示用の文字列（str）","エラー":"bool・非 int は TypeError。負の値は ValueError"}
def neo_resume_remaining_text(remaining: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(remaining, bool) or not isinstance(remaining, int):
        raise TypeError("remaining は int で指定してください")
    # 残りは 0 以上（負は仕様外）
    if remaining < 0:
        raise ValueError("remaining は 0 以上で指定してください")
    # 0 は学習が終わった状態として「完了」にする
    if remaining == 0:
        return "完了"
    return f"残り {remaining} ステップ"
