# 判断: 0・1・2 は固定の語に置き換え、それ以外は数字をそのまま示す。負の値は終了コードとして扱えないため ValueError にする。bool は int の部分型だが TypeError にする。
# {"責務": "プロセスの終了コードを日本語の説明にする", "処理": "0 は正常終了、1 は一般エラー、2 は使い方の誤りとし、それ以外は「終了コード N」と返す", "引数": {"code": "終了コード。0 以上の int（bool 不可）"}, "戻り値": "終了コードの説明文字列", "エラー": {"TypeError": "code が int でない、または bool", "ValueError": "code が負"}}
def neo_exit_code_text(code: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(code, bool) or not isinstance(code, int):
        raise TypeError("code は int で指定してください")
    # 負の終了コードは扱わない
    if code < 0:
        raise ValueError("code は 0 以上である必要があります")
    # 固定の説明がある値は語を返し、それ以外は数字を示す
    names = {0: "正常終了", 1: "一般エラー", 2: "使い方の誤り"}
    return names.get(code, f"終了コード {code}")
