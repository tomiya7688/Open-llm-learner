# 判断: 純粋関数。副作用なし。英小文字で始まり、英小文字・数字・アンダースコアだけの 1〜40 字なら ok。


# 道具の名前に使える最大の字数
_MAX_LEN = 40
# 先頭に使える字
_FIRST_CHARS = frozenset("abcdefghijklmnopqrstuvwxyz")
# 2 字目以降に使える字
_REST_CHARS = _FIRST_CHARS | frozenset("0123456789_")


# {"責務": "道具の名前が命名規則を満たすかを検査する", "処理": "str 型を確認し、字数が 1〜40 字で、先頭が英小文字、残りが英小文字・数字・アンダースコアかを確かめる", "引数": {"name": "道具の名前（str）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。規則を満たせば ok が True", "エラー": {"TypeError": "name が str でない（bool を含む）"}}
def neo_agent_tool_name_check(name: str) -> dict:
    # 型を先に確認する（str 以外は受け付けない）
    if isinstance(name, bool) or not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 字数と字の並びを確かめ、どれか一つでも違えば不正とする
    valid = (
        1 <= len(name) <= _MAX_LEN
        and name[0] in _FIRST_CHARS
        and all(ch in _REST_CHARS for ch in name)
    )
    if valid:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["道具の名前が不正"]}
