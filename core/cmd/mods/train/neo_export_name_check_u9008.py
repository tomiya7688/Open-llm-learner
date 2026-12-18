# 判断: 純粋関数。副作用なし。

# 名前に使ってよい文字の集合（英小文字・数字・ハイフン）
_ALLOWED_CHARS = frozenset("abcdefghijklmnopqrstuvwxyz0123456789-")
# 名前の先頭に使ってよい文字の集合（英小文字）
_FIRST_CHARS = frozenset("abcdefghijklmnopqrstuvwxyz")
# 名前の最大の字数
_MAX_LENGTH = 64


# {"責務": "書き出しの名前が形式どおりかを確かめる", "処理": "英小文字・数字・ハイフンだけか、先頭が英小文字か、64 字以下かを順に確かめ、違えば problems に「名前の形式が違う」を入れる", "引数": {"name": "書き出しの名前（str）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。形式が正しければ ok は True で problems は空", "エラー": {"TypeError": "name が str でない"}}
def neo_export_name_check_u9008(name: str) -> dict:
    # 型を先に確認する（bool などは str として扱わない）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空文字・文字の種類・先頭の文字・字数を確かめる（空は先頭の条件で不合格になる）
    valid = (
        len(name) <= _MAX_LENGTH
        and len(name) > 0
        and name[0] in _FIRST_CHARS
        and all(ch in _ALLOWED_CHARS for ch in name)
    )
    if not valid:
        return {"ok": False, "problems": ["名前の形式が違う"]}
    return {"ok": True, "problems": []}
