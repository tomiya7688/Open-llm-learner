# 判断: 課題数が 1 以上なら ok、0 は problems に「評価の課題がない」を入れて ok を false にする。課題数は 0 以上の int に限り、bool は int として扱わない。
# {"責務": "評価用の課題数が評価に使えるかを判定する", "処理": "課題数が 1 以上なら ok を true にし、0 なら problems に「評価の課題がない」を入れて ok を false にする", "引数": {"count": "評価用の課題数。0 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_bench_pick_check(count: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 課題が 1 つもなければ評価できない
    if count == 0:
        return {"ok": False, "problems": ["評価の課題がない"]}
    return {"ok": True, "problems": []}
