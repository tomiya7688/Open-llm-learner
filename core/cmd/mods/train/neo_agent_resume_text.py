# 判断: 純粋関数。副作用なし。
# {"責務":"再開する段階の番号を利用者向けの文言にする","処理":"stage を「段階 N から再開」の形式の文字列にする","引数":"stage: 再開の段階（int、0 以上）","戻り値":"「段階 N から再開」の形式の文字列（str）","エラー":"TypeError: stage が int でない場合、または bool の場合。ValueError: stage が負の場合"}
def neo_agent_resume_text(stage: int) -> str:
    # 型を先に確認する（bool は int の一種だが拒否する）
    if isinstance(stage, bool) or not isinstance(stage, int):
        raise TypeError("stage は int で指定してください")
    # 範囲を確認する
    if stage < 0:
        raise ValueError("stage は 0 以上である必要があります")
    return f"段階 {stage} から再開"
