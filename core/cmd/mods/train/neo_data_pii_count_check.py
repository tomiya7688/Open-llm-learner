# 判断: 純粋関数。副作用なし。

# {"責務":"個人情報の疑いの件数が 0 かを検査する","処理":"bool を除く int か確かめ、負の値は拒否し、0 なら合格、1 以上なら問題として記録する","引数":{"count":"個人情報の疑いの件数（int、0 以上）"},"戻り値":"{\"ok\": bool, \"problems\": list} の辞書","エラー":{"TypeError":"count が int でない（bool を含む）","ValueError":"count が負の値"}}
def neo_data_pii_count_check(count: int) -> dict:
    # bool は int の一種だが、件数としては扱わない
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    # 0 件のときだけ合格にする
    if count == 0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["個人情報の疑いあり"]}
