# 判断: 純粋関数。副作用なし。


# {"責務": "重複の割合を表示用の文字列にする", "処理": "割合に 100 を掛け、小数 1 桁の「重複 N.N%」の形で返す", "引数": {"rate": "重複の割合。0.0 以上 1.0 以下の float（int と bool は不可）"}, "戻り値": "「重複 N.N%」の形の文字列", "エラー": {"TypeError": "rate が float でない（int と bool を含む）", "ValueError": "rate が 0.0 未満、1.0 超過、または NaN"}}
def neo_data_dup_ratio_text(rate: float) -> str:
    # 型を先に確認する（int や bool は float として扱わない）
    if not isinstance(rate, float):
        raise TypeError("rate は float で指定してください")
    # 範囲外と NaN は比較が成り立たないので、この条件で拒否する
    if not (0.0 <= rate <= 1.0):
        raise ValueError("rate は 0.0 以上 1.0 以下である必要があります")
    # 百分率にして小数 1 桁で表示する
    return f"重複 {rate * 100:.1f}%"
