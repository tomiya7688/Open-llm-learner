# 判断: 所有者名と名前は英数と -_. だけを許し、区切りの / は組み立てる側で付ける。空・スラッシュ・規則外は ValueError にする。
import re


_PART_PATTERN = re.compile(r"[A-Za-z0-9._-]+")


# {"責務": "所有者名と名前から owner/name の形のモデル ID を作る", "処理": "両方が str かを確認し、それぞれが空でなく / を含まず英数と -_. だけかを調べる。合えば owner/name を組み立てる", "引数": {"owner": "所有者名（str）。英数と -_. だけ", "name": "モデル名（str）。英数と -_. だけ"}, "戻り値": "owner/name の形の文字列", "エラー": {"TypeError": "owner または name が str でない", "ValueError": "空、スラッシュを含む、または英数と -_. 以外の文字を含む"}}
def model_id_text(owner: str, name: str) -> str:
    # 両方の型を先に確認する
    for value in (owner, name):
        if not isinstance(value, str):
            raise TypeError("owner と name は str で指定してください")
    # 順に、空・スラッシュ・規則外の文字を拒否する
    for value in (owner, name):
        if value == "":
            raise ValueError("空の名前は使えません")
        if "/" in value:
            raise ValueError("スラッシュは使えません: " + value)
        if not _PART_PATTERN.fullmatch(value):
            raise ValueError("英数と -_. 以外の文字は使えません: " + value)
    return owner + "/" + name
