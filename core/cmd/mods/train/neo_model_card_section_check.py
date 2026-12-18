# 判断: 純粋関数。副作用なし。

# 説明書に必ず必要な節の名前
REQUIRED_SECTIONS = ("用途", "学習データ", "制限", "評価")


# {"責務": "モデルの説明書に必須の節が全部あるかを判定する", "処理": "sections に必須の節（用途・学習データ・制限・評価）が全部あれば ok を True にする。足りない節の名前を sorted で並べて problems に入れる", "引数": {"sections": "説明書の節の名前の list[str]"}, "戻り値": "ok と problems を持つ辞書（ok は bool、problems は list[str]）", "エラー": {"TypeError": "sections が list でない、または要素が str でない"}}
def neo_model_card_section_check(sections: list[str]) -> dict:
    # 型を先に確認する
    if not isinstance(sections, list):
        raise TypeError("sections は list で指定してください")
    for item in sections:
        if not isinstance(item, str):
            raise TypeError("sections の要素は str で指定してください")
    # 必須の節のうち、無いものを集める
    present = set(sections)
    missing = sorted(name for name in REQUIRED_SECTIONS if name not in present)
    # 足りないものが無ければ ok とする
    return {"ok": len(missing) == 0, "problems": missing}
