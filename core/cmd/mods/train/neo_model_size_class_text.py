# 判断: パラメータ数は 1 以上の int のみ有効とする。0 以下は ValueError、bool と float は TypeError にする（小数のパラメータ数は存在しないため型で弾く）。
# 区分の境界: 1 億（10^8）ちょうどは「中」、10 億（10^9）ちょうどは「大」に入る。境界値は上の区分へ送る。
SMALL_LIMIT = 100_000_000
LARGE_LIMIT = 1_000_000_000


# {"責務": "パラメータ数から規模区分の名前と表示文を決める", "処理": "型と範囲を検査し、1 億未満・10 億未満・それ以上の三区分のいずれかに振り分ける", "引数": {"params": "パラメータ数（int、1 以上）"}, "戻り値": "{\"class\": str, \"text\": str} の辞書。class は small・medium・large のいずれか", "エラー": {"TypeError": "params が int でない場合（bool を含む）", "ValueError": "params が 0 以下の場合"}}
def model_size_class_text(params: int) -> dict:
    # 型を先に確認する（bool は int の一種だが、個数としては意味が無いので弾く）
    if isinstance(params, bool) or not isinstance(params, int):
        raise TypeError("params は int で指定してください")
    # 0 以下はモデルとして存在しない値なので、区分を決める前に止める
    if params <= 0:
        raise ValueError("params は 1 以上である必要があります")
    # 小さい区分から順に判定する。各境界は「以上」側に入るよう < で比べる
    if params < SMALL_LIMIT:
        return {"class": "small", "text": "小（1 億未満）"}
    if params < LARGE_LIMIT:
        return {"class": "medium", "text": "中（1 億〜10 億未満）"}
    return {"class": "large", "text": "大（10 億以上）"}
