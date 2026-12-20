# 画像生成の出力ファイル名を、既存の名前と重ならないように決める純粋な関数（N03）。
# 標準ライブラリのみを使い、ファイルの作成・削除や外部への接続は行わない。

import re

# 拡張子の許す形（"." で始まり、英数字だけが続く）
_EXT_PATTERN = re.compile(r"\.[A-Za-z0-9]+")


# {"責務":"既存の名前の一覧を見て、base と ext から重ならない出力ファイル名を 1 つ決める",
#  "処理":["base と ext の形を検査する（違えば ValueError）","base.ext が既存の一覧に無ければ、それを返す","塞がっていれば base-2.ext, base-3.ext ... の順に最初の空き名を返す"],
#  "引数":{"existing":"既に使われているファイル名の文字列の列","base":"ファイル名の基になる文字列（空は不可。/ と \\ を含めない）","ext":"拡張子（. で始まる英数字。例: .png）"},
#  "戻り値":"重ならないファイル名（例: base.ext、base-2.ext）の文字列",
#  "副作用":"なし（引数の existing は変更しない）",
#  "エラー":"base が空、または / か \\ を含む場合、ext が . で始まらない・英数字以外を含む場合は ValueError。base・ext が文字列でない、existing が文字列の列でない場合は TypeError",
#  "補足":"既存の名前との比較は完全一致で行う。2 から数えるので、1 つ目の空きは base-2.ext になる"}
def dedupe_image_filename(existing: list[str], base: str, ext: str) -> str:
    # 型を先に確かめる（文字列の列でない入力は TypeError）
    if not isinstance(base, str) or not isinstance(ext, str):
        raise TypeError("base と ext は文字列で指定してください")
    if not isinstance(existing, (list, tuple, set, frozenset)) or not all(
        isinstance(name, str) for name in existing
    ):
        raise TypeError("existing は文字列の列で指定してください")

    # base の形を検査する（空、または区切り文字を含むものは不可）
    if base == "":
        raise ValueError("base が空です")
    if "/" in base or "\\" in base:
        raise ValueError("base に / や \\ は使えません")

    # ext の形を検査する（. で始まる英数字だけ）
    if _EXT_PATTERN.fullmatch(ext) is None:
        raise ValueError("ext は . で始まる英数字だけにしてください（例: .png）")

    # 既存の名前を集合にして、完全一致で重なりを調べる
    used = set(existing)

    # 空いていれば base.ext をそのまま返す
    candidate = base + ext
    if candidate not in used:
        return candidate

    # 塞がっていれば、2 から数えて最初の空き名を返す
    number = 2
    while True:
        candidate = f"{base}-{number}{ext}"
        if candidate not in used:
            return candidate
        number += 1
