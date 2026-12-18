# 判断: 純粋関数。副作用なし。


# 対応している文字コードの一覧
_SUPPORTED_ENCODINGS = ("utf-8", "utf-16", "shift_jis", "euc_jp")


# {"責務": "文字コードが対応済みかを判定する", "処理": "utf-8・utf-16・shift_jis・euc_jp のいずれかなら ok とし、他は問題「文字コードが未対応」を入れて返す", "引数": {"encoding": "文字コード名（str）"}, "戻り値": "ok と problems を持つ辞書。problems は問題の文字列の一覧", "エラー": {"TypeError": "encoding が str でない"}}
def neo_data_encoding_check_u9350(encoding: str) -> dict:
    # 型を先に確認する
    if not isinstance(encoding, str):
        raise TypeError("encoding は str で指定してください")
    # 対応一覧に含まれれば ok、無ければ問題として返す
    if encoding in _SUPPORTED_ENCODINGS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["文字コードが未対応"]}
