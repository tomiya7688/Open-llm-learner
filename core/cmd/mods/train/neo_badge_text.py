# 判断: 未知の状態（空文字・大文字違いを含む）は既定の文言で代用せず ValueError にする。表示の誤りを隠さないため。
BADGE_TEXTS = {
    "running": "実行中",
    "stopped": "停止",
    "failed": "失敗",
}


# {"責務": "状態名をバッジに表示する日本語の文言に変換する", "処理": "型を確認し、対応表から文言を引く。対応表に無い状態は ValueError にする", "引数": {"state": "状態名。running・stopped・failed のいずれかの str"}, "戻り値": "バッジに表示する日本語の文言（例: 実行中）", "エラー": {"TypeError": "state が str でない場合（bool を含む）", "ValueError": "state が対応表に無い場合（大文字違いや空文字も含む）"}}
def badge_text(state: str) -> str:
    # 型を先に確認する（None や数値は状態名として扱わない）
    if not isinstance(state, str):
        raise TypeError("state は str で指定してください")
    # 対応表に完全一致する状態だけを受け付ける。大文字小文字は区別する（状態名は小文字の規約のため）
    if state not in BADGE_TEXTS:
        raise ValueError(f"未知の状態です: {state!r}")
    return BADGE_TEXTS[state]
