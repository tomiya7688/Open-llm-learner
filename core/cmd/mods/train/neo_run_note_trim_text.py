# 判断: 純粋関数。副作用なし。

# {"責務": "実行の覚え書きを表示用に整える", "処理": "前後の空白を除き、100 字を超える分は先頭 100 字に「…」を付けて切る", "引数": {"note": "実行の覚え書き（str）"}, "戻り値": "整形後の str", "エラー": {"TypeError": "note が str でない"}}
def neo_run_note_trim_text(note: str) -> str:
    # 型を先に確認する
    if not isinstance(note, str):
        raise TypeError("note は str で指定してください")
    # 前後の空白を除く
    stripped = note.strip()
    # 100 字を超える分は切って「…」を付ける
    if len(stripped) > 100:
        return stripped[:100] + "…"
    return stripped
