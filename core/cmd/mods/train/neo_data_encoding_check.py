# 判断: 純粋関数。副作用なし。文字コードが utf-8 か utf-8-sig なら ok、他は問題として返す。


# 対応している文字コードの一覧
_SUPPORTED_ENCODINGS = ("utf-8", "utf-8-sig")


# {"責務":"データの文字コードが対応済みかを判定する","処理":"str 型を確認し、対応一覧に含まれるかを調べて ok と problems を作る","引数":{"encoding":"文字コード名（str）"},"戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":{"TypeError":"encoding が str でない（bool を含む）"}}
def neo_data_encoding_check(encoding: str) -> dict:
    # 型を先に確認する（bool は int 扱いのため除外する）
    if isinstance(encoding, bool) or not isinstance(encoding, str):
        raise TypeError("encoding は str で指定してください")
    # 対応一覧に無ければ未対応として問題を積む
    if encoding in _SUPPORTED_ENCODINGS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["文字コードが未対応"]}
