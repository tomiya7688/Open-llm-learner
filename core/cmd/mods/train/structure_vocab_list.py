# 判断: 構造記号の並びは、各形式で文法上よく現れる順にした。json は { [ : , 、xml は </ /> < > = "、csv は , 改行、markdown_table は | - :、latex は \begin{ \end{ { } [ ] $、code は ( ) { } [ ] ; ,、plain は空の列とする。
# 形式名と構造記号の既定の並びの表。値は呼び出しごとに新しい辞書として返す。
_VOCAB = {
    "json": ["{", "}", "[", "]", ":", ","],
    "xml": ["</", "/>", "<", ">", "=", "\""],
    "csv": [",", "\n"],
    "markdown_table": ["|", "-", ":"],
    "latex": ["\\begin{", "\\end{", "{", "}", "[", "]", "$"],
    "code": ["(", ")", "{", "}", "[", "]", ";", ","],
    "plain": [],
}


# {
#   "責務": {"structure_vocab_list": "形式名から構造記号の一覧（順番つき）を返す"},
#   "処理": [
#     "形式名が文字列であることを確かめる",
#     "空の名前と未知の名前を拒否する",
#     "既定の並びの表から該当の一覧を新しいリストにコピーして返す"
#   ],
#   "引数": {"format_name": "形式名（json・xml・csv・markdown_table・latex・code・plain のいずれか）"},
#   "戻り値": {
#     "format": "形式名",
#     "tokens": "構造記号の列（順番に意味がある）"
#   },
#   "エラー": {
#     "TypeError": "format_name が文字列でない",
#     "ValueError": "format_name が空、または既知の形式名でない"
#   },
#   "補足": ["plain は構造記号を持たないため tokens は空の列になる"]
# }
def structure_vocab_list(format_name):
    # 型と空の入力を確かめる
    if not isinstance(format_name, str):
        raise TypeError("format_name は文字列である必要があります")
    if format_name == "":
        raise ValueError("format_name が空です")
    # 既定の表に無い形式名は拒否する
    if format_name not in _VOCAB:
        raise ValueError(f"未知の形式名です: {format_name}")

    # 表のリストをコピーして返し、表の内容が呼び出し側で変わらないようにする
    return {"format": format_name, "tokens": list(_VOCAB[format_name])}
