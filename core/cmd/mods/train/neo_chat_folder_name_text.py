# 判断: 純粋関数。副作用なし。
# {"責務":"フォルダ名の前後の空白を取り、長すぎる名前を 64 文字以内に切り詰める","処理":"name の型を確かめ、前後の空白を取る。空なら ValueError にする。64 文字を超えるなら先頭 63 文字に「…」を付ける","引数":{"name":"フォルダ名（str）"},"戻り値":"整えたフォルダ名（str）。64 文字以内","エラー":{"TypeError":"name が str でない（bool や数値を含む）","ValueError":"前後の空白を取った後が空"}}
def neo_chat_folder_name_text(name: str) -> str:
    # 型を先に確かめる（str 以外は名前として扱わない）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 前後の空白を取り、空なら値エラーにする
    trimmed = name.strip()
    if trimmed == "":
        raise ValueError("フォルダ名が空です")
    # 64 文字を超える時は先頭 63 文字と「…」で 64 文字以内にする
    if len(trimmed) > 64:
        return trimmed[:63] + "…"
    return trimmed
