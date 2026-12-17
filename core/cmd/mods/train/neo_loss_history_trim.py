# 判断: 損失履歴は末尾の保持件数だけを新しい list に写し、引数の list は変えない。型違い（bool を含む）は TypeError、保持件数が 1 未満は ValueError とする。


# {"責務": "損失履歴の末尾だけを残す", "処理": "losses の型と要素、keep の型を確かめ、keep が 1 以上か確かめてから末尾を新しい list に写す", "引数": {"losses": "損失の list（要素は float または int）", "keep": "保持する件数（1 以上の int）"}, "戻り値": "末尾 keep 件の新しい list（件数が足りなければ全件）", "副作用": "なし。引数の list は変更しない", "エラー": {"TypeError": "losses が list でない、要素が数値でない（bool を含む）、または keep が int でない（bool を含む）", "ValueError": "keep が 1 未満"}}
def loss_history_trim(losses: list, keep: int) -> list:
    # 型を先に確かめる（bool は数値として扱わない）
    if not isinstance(losses, list):
        raise TypeError("losses は list で指定してください")
    if isinstance(keep, bool) or not isinstance(keep, int):
        raise TypeError("keep は int で指定してください")
    for value in losses:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("losses の要素は数値で指定してください")
    # 保持件数の範囲を確かめる
    if keep < 1:
        raise ValueError("keep は 1 以上である必要があります")
    # 末尾から keep 件を新しい list として返す（件数が足りなければ全件）
    return list(losses[-keep:])
