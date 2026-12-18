# 判断: 純粋関数。副作用なし。


# {"責務": "長すぎる行の数が上限以下かを検査する", "処理": "長すぎる行の数が上限以下なら ok とし、超えたら問題「長すぎる行が多い」を入れて返す", "引数": {"long_count": "長すぎる行の数。0 以上の int（bool は不可）", "limit": "上限。0 以上の int（bool は不可）"}, "戻り値": "ok と problems を持つ辞書。problems は問題の文字列の一覧", "エラー": {"TypeError": "long_count または limit が int でない（bool を含む）", "ValueError": "long_count または limit が 0 未満"}}
def neo_data_long_row_check(long_count: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(long_count, bool) or not isinstance(long_count, int):
        raise TypeError("long_count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if long_count < 0 or limit < 0:
        raise ValueError("long_count と limit は 0 以上である必要があります")
    # 上限を超えた時だけ問題にする
    if long_count > limit:
        return {"ok": False, "problems": ["長すぎる行が多い"]}
    return {"ok": True, "problems": []}
