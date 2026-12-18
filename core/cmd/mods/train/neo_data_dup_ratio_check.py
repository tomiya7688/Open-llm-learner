# 判断: 純粋関数。副作用なし。


# {"責務": "重複の割合が上限 0.2 以下かを検査する", "処理": "重複の割合が 0.2 以下なら ok とし、超えたら問題「重複が多い」を入れて返す", "引数": {"rate": "重複の割合。0.0 以上 1.0 以下の float（int と bool は不可）"}, "戻り値": "ok と problems を持つ辞書。problems は問題の文字列の一覧", "エラー": {"TypeError": "rate が float でない（int と bool を含む）", "ValueError": "rate が 0.0 未満、1.0 超過、または NaN"}}
def neo_data_dup_ratio_check(rate: float) -> dict:
    # 型を先に確認する（int や bool は float として扱わない）
    if not isinstance(rate, float):
        raise TypeError("rate は float で指定してください")
    # 範囲外と NaN は比較が成り立たないので、この条件で拒否する
    if not (0.0 <= rate <= 1.0):
        raise ValueError("rate は 0.0 以上 1.0 以下である必要があります")
    # 上限 0.2 を超えた時だけ問題にする
    if rate <= 0.2:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["重複が多い"]}
