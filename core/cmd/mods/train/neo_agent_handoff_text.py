# 判断: 純粋関数。副作用なし。


# {"責務":"エージェントの引き継ぎ文を作る","処理":"要約と段階の型と範囲を確認し、空でない要約なら「段階 N で引き継ぎ: 要約」の形の文字列を作る","引数":{"summary":"引き継ぎの要約（str、空でない）","stage":"段階（int、0 以上）"},"戻り値":"「段階 N で引き継ぎ: 要約」の形の str","エラー":{"TypeError":"summary が str でない、または stage が int でない（bool を含む）時","ValueError":"summary が空（空白のみを含む）、または stage が負の時"}}
def neo_agent_handoff_text(summary: str, stage: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if not isinstance(summary, str):
        raise TypeError("summary は str で指定してください")
    if isinstance(stage, bool) or not isinstance(stage, int):
        raise TypeError("stage は int で指定してください")
    # 要約は空でないことを求める
    if summary.strip() == "":
        raise ValueError("summary は空にできません")
    # 段階は 0 以上である必要がある
    if stage < 0:
        raise ValueError("stage は 0 以上である必要があります")
    return f"段階 {stage} で引き継ぎ: {summary}"
