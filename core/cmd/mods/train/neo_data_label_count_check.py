# 判断: 純粋関数。副作用なし。


# 「ラベルの種類」の上限（この数を超えると問題にする）
_LABEL_COUNT_MAX = 1000


# {"責務":"ラベルの種類の数が上限以下かを検査する","処理":"int 型を確認し、0 未満は ValueError とする。0 以上 1000 以下なら ok とし、1000 を超えたら問題「ラベルの種類が多すぎる」を入れて返す","引数":{"count":"ラベルの種類（int、0 以上）"},"戻り値":"ok と problems を持つ辞書。problems は問題の文字列の一覧","エラー":{"TypeError":"count が int でない（bool を含む）","ValueError":"count が 0 未満"}}
def neo_data_label_count_check(count: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の値は仕様の範囲外なので ValueError にする
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 上限以下なら ok、超えたら問題にする
    if count <= _LABEL_COUNT_MAX:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ラベルの種類が多すぎる"]}
