# 判断: 純粋関数。副作用なし。


# {"責務": "見出しの段が 1〜6 の範囲にあるか検査する", "処理": "型を検査し、1 以上 6 以下なら ok、外れたら problems に理由を入れる", "引数": {"level": "見出しの段（int）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]}", "エラー": {"TypeError": "level が int でない、または bool"}}
def neo_chat_markdown_heading_check(level: int) -> dict:
    # bool は int のサブクラスなので、数値判定より前に明示的に弾く
    if isinstance(level, bool) or not isinstance(level, int):
        raise TypeError("見出しの段は int で指定してください")
    # Markdown の見出しは # の1個から6個までしかないため、範囲外は不正とする
    if 1 <= level <= 6:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["見出しの段が範囲外"]}
