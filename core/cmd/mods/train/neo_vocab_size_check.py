# 判断: 語彙サイズの許容範囲は 256 以上 200000 以下の両端を含む。範囲外は例外にせず problems で返す。型違い（bool を含む）は TypeError とする。


# {"責務": "語彙サイズが 256 以上 200000 以下かを検査する", "処理": "型を確かめ、範囲内なら ok、範囲外なら問題の一覧を返す", "引数": {"size": "語彙サイズ（int）"}, "戻り値": "{ok: bool, problems: list[str]} の辞書", "エラー": {"TypeError": "size が int でない（bool を含む）"}}
def neo_vocab_size_check(size: int) -> dict:
    # bool は int の一種だが語彙サイズとしては扱わない
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError("size は int で指定してください")
    # 両端を含む範囲で判定する
    if 256 <= size <= 200000:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["語彙サイズが範囲外"]}
