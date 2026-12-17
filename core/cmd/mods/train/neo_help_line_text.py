# 判断: フラグ名と説明の整形は文字列の空白判定だけで行い、「--名前」と説明の間は 2 つの空白の固定形にする。
# {"責務": "コマンドのフラグ名と説明を、ヘルプの 1 行にする", "処理": "name の前に -- を付け、説明との間に 2 つの空白を入れて連結する。どちらかが空または空白のみなら ValueError", "引数": {"name": "フラグ名（-- を付けない）。空でない str", "desc": "説明文。空でない str"}, "戻り値": "「--name  説明」の形の 1 行文字列", "エラー": {"TypeError": "name または desc が str でない", "ValueError": "name または desc が空または空白のみ"}}
def neo_help_line_text(name: str, desc: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str) or not isinstance(desc, str):
        raise TypeError("name と desc は str で指定してください")
    # 空の入力はヘルプの行として意味がないため拒否する
    if name.strip() == "" or desc.strip() == "":
        raise ValueError("name と desc は空にできません")
    # フラグ名の前に -- を付け、説明との間を 2 つの空白で区切る
    return f"--{name}  {desc}"
