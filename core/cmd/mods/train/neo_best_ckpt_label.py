# 判断: 仕様の「bool は TypeError」と矛盾しないよう、判定値は int の 1（最良）と 0（それ以外）だけを受け付ける。bool・他の型は TypeError、他の int は ValueError とする。


# {"責務": "チェックポイントが最良かを表示語にする", "処理": "is_best が int（bool を除く）か確かめ、値が 1 なら「最良」、0 なら「-」を返す", "引数": {"is_best": "最良なら 1、それ以外なら 0（int のみ）"}, "戻り値": "「最良」または「-」", "副作用": "なし", "エラー": {"TypeError": "is_best が int でない（bool を含む）", "ValueError": "is_best が 0 でも 1 でもない int"}}
def best_ckpt_label(is_best: int) -> str:
    # 型を先に確かめる（bool は int の一種だが判定値としては不正なので除く）
    if isinstance(is_best, bool) or not isinstance(is_best, int):
        raise TypeError("is_best は int（1 または 0）で指定してください")
    # 値の範囲を確かめる
    if is_best not in (0, 1):
        raise ValueError("is_best は 0 または 1 で指定してください")
    return "最良" if is_best == 1 else "-"
