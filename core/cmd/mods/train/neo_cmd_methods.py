# 手法の登録（name と adopted の辞書の一覧）を、Markdown の表の文字列にする純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 名前の検査は neo_registry_check 相当として本モジュールの中で行う（該当するモジュールが無いため）。空の名前（空白のみを含む）は ValueError にする
# 判断: 名前の中の「|」は表が崩れないように「\|」へ置き換える。改行を含む名前は ValueError にする
# 判断: 空の一覧はヘッダと区切り行だけの表にする
# 判断: adopted が bool でなければ TypeError にする

from __future__ import annotations

# 表のヘッダと区切り行
HEADER = "| 手法 | 採用 |"
SEPARATOR = "| --- | --- |"


# {"責務":"手法の登録の一覧を、Markdown の表（手法と採用の 2 列）の文字列にする",
#  "処理":["registry が一覧か確かめる","各要素が辞書で、name（str）と adopted（bool）を持つか確かめる","name が空白だけでないか、改行を含まないか確かめる","name の「|」を「\\|」へ置き換え、採用を「はい」か「いいえ」にして行にする","ヘッダ・区切り行・各行を改行で連結する"],
#  "引数":{"registry":"{name: str, adopted: bool} の辞書の一覧"},
#  "戻り値":{"table":"ヘッダ「| 手法 | 採用 |」、区切り行、各行「| name | はい/いいえ |」を改行で連結した str"},
#  "副作用":"なし（引数の registry は変えない）",
#  "エラー":{"TypeError":"registry が一覧でない時、要素が辞書でない時、name が str でない時、または adopted が bool でない時","ValueError":"name が無い時、adopted が無い時、name が空白だけの時、または name に改行がある時"},
#  "補足":["空の一覧なら、ヘッダと区切り行だけの表を返す"]}
def methods_table(registry: list) -> str:
    # 登録の一覧は list で受け取る
    if not isinstance(registry, list):
        raise TypeError("registry は list で指定してください")

    # ヘッダと区切り行を先頭に置く
    lines = [HEADER, SEPARATOR]
    for entry in registry:
        if not isinstance(entry, dict):
            raise TypeError("登録の各要素は dict で指定してください")

        # 名前は空でない一行の str でなければならない
        if "name" not in entry:
            raise ValueError("登録に name がありません")
        name = entry["name"]
        if not isinstance(name, str):
            raise TypeError("name は str で指定してください")
        if name.strip() == "":
            raise ValueError("name は空にできません")
        if "\n" in name or "\r" in name:
            raise ValueError("name は一行で指定してください")

        # 採用の有無は bool で与える
        if "adopted" not in entry:
            raise ValueError("登録に adopted がありません")
        adopted = entry["adopted"]
        if not isinstance(adopted, bool):
            raise TypeError("adopted は bool で指定してください")

        # 表の行にする。名前の「|」は表が崩れないようにエスケープする
        mark = "はい" if adopted else "いいえ"
        lines.append("| " + name.replace("|", "\\|") + " | " + mark + " |")

    return "\n".join(lines)
