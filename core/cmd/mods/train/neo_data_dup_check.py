# 判断: 純粋関数。副作用なし。


# {"責務": "データの重複率が上限以下かを検査する", "処理": "重複率が上限以下なら ok とし、超えたら問題「重複が多い」を入れて返す", "引数": {"rate": "重複率。0 以上 1 以下の float", "limit": "上限。0 以上 1 以下の float"}, "戻り値": "ok と problems を持つ辞書。problems は問題の文字列の一覧", "エラー": {"TypeError": "rate または limit が float でない（bool を含む）", "ValueError": "rate または limit が 0 未満・1 超過"}}
def neo_data_dup_check(rate: float, limit: float) -> dict:
    # 型を先に確認する（int や bool は float として扱わない）
    if not isinstance(rate, float) or not isinstance(limit, float):
        raise TypeError("rate と limit は float で指定してください")
    # 値の範囲を確認する
    if not (0.0 <= rate <= 1.0) or not (0.0 <= limit <= 1.0):
        raise ValueError("rate と limit は 0 以上 1 以下である必要があります")
    # 上限を超えた時だけ問題にする
    if rate > limit:
        return {"ok": False, "problems": ["重複が多い"]}
    return {"ok": True, "problems": []}
