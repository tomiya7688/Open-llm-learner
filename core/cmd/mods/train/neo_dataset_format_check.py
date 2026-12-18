# 判断: 純粋関数。副作用なし。


# {"責務": "データの形式が対応している種類かを検査する", "処理": "fmt が jsonl・txt・csv・md のいずれかなら ok を返す。それ以外は problems に「データ形式が未対応」を入れて返す", "引数": {"fmt": "データの形式。str（大文字小文字は区別する）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "fmt が str でない"}}
def neo_dataset_format_check(fmt: str) -> dict:
    # 型を先に確認する
    if not isinstance(fmt, str):
        raise TypeError("fmt は str で指定してください")
    # 対応している形式の一覧
    supported = ("jsonl", "txt", "csv", "md")
    # 一覧に含まれれば問題なし
    if fmt in supported:
        return {"ok": True, "problems": []}
    # 含まれなければ未対応として報告する
    return {"ok": False, "problems": ["データ形式が未対応"]}
