# 判断: 対応する拡張子は txt・md・csv・jsonl・json の小文字一致のみとする（仕様表に無い正規化は行わない）。文字列以外は TypeError とする。


# {"責務": "文章ファイルの拡張子が対応形式かを判定する", "処理": "ext が対応する 5 種の拡張子のいずれかなら ok、それ以外は problems に「未対応の形式」を入れて返す", "引数": {"ext": "拡張子（例: txt）。str"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "ext が str でない"}}
def neo_text_ext_check(ext: str) -> dict:
    # 型を先に確認する
    if not isinstance(ext, str):
        raise TypeError("ext は str で指定してください")
    # 対応する拡張子の一覧と照合する
    supported = ("txt", "md", "csv", "jsonl", "json")
    if ext in supported:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未対応の形式"]}
