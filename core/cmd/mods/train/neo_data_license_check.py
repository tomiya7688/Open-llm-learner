# 判断: 純粋関数。副作用なし。


# 扱うライセンスの符号の一覧
_LICENSE_CODES = ("own", "cc0", "cc_by", "cc_by_sa", "other")


# {"責務":"データのライセンスの符号が扱える種類かを検査する","処理":"str 型を確認し、own・cc0・cc_by・cc_by_sa・other のいずれなら ok とする。他は問題「ライセンスが不明」を入れて返す","引数":{"code":"ライセンスの符号（str）"},"戻り値":"ok と problems を持つ辞書。problems は問題の文字列の一覧","エラー":{"TypeError":"code が str でない（bool を含む）"}}
def neo_data_license_check(code: str) -> dict:
    # 型を先に確認する（bool は除外する）
    if isinstance(code, bool) or not isinstance(code, str):
        raise TypeError("code は str で指定してください")
    # 扱える符号なら ok、それ以外は問題にする
    if code in _LICENSE_CODES:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ライセンスが不明"]}
