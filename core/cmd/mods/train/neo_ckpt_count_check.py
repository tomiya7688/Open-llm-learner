# 判断: 件数が上限ちょうどなら ok とする（上限までは保存可能）。件数が負または上限の範囲外は ValueError、型違い（bool を含む）は TypeError とし、上限超過は problems に入れて返す。


# {"責務": "保存済みチェックポイントの件数が上限以下かを判定する", "処理": "count と limit の型と範囲を確認し、count が limit 以下なら ok を True にする。超えた場合は problems に理由を入れて ok を False にする", "引数": {"count": "保存件数。0 以上の int", "limit": "上限件数。1 以上の int"}, "戻り値": "ok（bool）と problems（list of str）を持つ辞書。ok が True のとき problems は空", "エラー": {"TypeError": "count または limit が int でない（bool を含む）", "ValueError": "count が負、または limit が 1 未満"}}
def neo_ckpt_count_check(count: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 引数の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限を超えた場合は問題として一覧に入れる
    problems = []
    if count > limit:
        problems.append(f"保存件数 {count} が上限 {limit} を超えています")
    return {"ok": not problems, "problems": problems}
