# 判断: 純粋関数。副作用なし。
# {"責務":"会話の取り込み形式が扱えるものかを判定し、扱えなければ問題を返す","処理":"fmt の型を確認し、md・txt・json のどれかなら ok、それ以外は problems に「取り込めない形式」を入れる","引数":{"fmt":"取り込みの形式の記号（str）"},"戻り値":"{\"ok\": bool, \"problems\": [...]} の dict","エラー":{"TypeError":"fmt が str でない"}}
_IMPORT_FORMATS = ("md", "txt", "json")


def chat_import_format_check(fmt: str) -> dict:
    # 型を先に確認する
    if not isinstance(fmt, str):
        raise TypeError("fmt は str で指定してください")
    # 扱える形式なら ok、それ以外は問題を記録する
    if fmt in _IMPORT_FORMATS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["取り込めない形式"]}
