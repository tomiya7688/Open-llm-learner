# 判断: 未知のエラーコード（空文字・大文字違いを含む）は例外にせず、汎用の見出し「エラー」を返す。エラー表示の途中で落ちないようにするため。
TITLE_TEXTS = {
    "not_found": "見つかりません",
    "invalid_input": "入力が正しくありません",
    "no_memory": "メモリが足りません",
    "no_disk": "空き容量が足りません",
    "timeout": "時間切れです",
}
# 未知のコードに使う汎用の見出し
DEFAULT_TITLE = "エラー"


# {"責務": "エラーコードを利用者に見せる日本語の見出しに変換する", "処理": "型を確認し、対応表から見出しを引く。対応表に無いコードは汎用の見出し「エラー」を返す", "引数": {"code": "エラーコード。not_found・invalid_input・no_memory・no_disk・timeout のいずれかの str"}, "戻り値": "表示用の日本語の見出し", "エラー": {"TypeError": "code が str でない場合（bool を含む）"}}
def error_title_text(code: str) -> str:
    # 型を先に確認する（None や数値はエラーコードとして扱わない）
    if not isinstance(code, str):
        raise TypeError("code は str で指定してください")
    # 未知のコードは例外にせず汎用の見出しで代用する。
    # 画面にエラーを出す場面で落ちると、本来の失敗内容より表示の失敗が目立つため
    return TITLE_TEXTS.get(code, DEFAULT_TITLE)
