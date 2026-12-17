# 判断: 空文字、絶対パス、「..」を含むパス、NUL 文字を問題とする。区切りは / と \ の両方を見る。Windows のドライブ指定（C:）も絶対パスとして扱う。非 str は TypeError とし、問題は例外にせず problems に集める。
import re

# ドライブ文字で始まるパス（例: C:\data）を検出する
_DRIVE_PATTERN = re.compile(r"^[A-Za-z]:")


# {"責務": "相対パスとして安全かを検査し、ok と問題点の一覧を返す", "処理": "型を確認し、空、先頭の区切りやドライブ指定による絶対パス、「..」の混入、NUL 文字を順に調べて問題文を集める", "引数": {"path": "検査する相対パスの文字列"}, "戻り値": "ok（問題が無ければ True）と problems（日本語の問題文の一覧）を持つ dict", "エラー": {"TypeError": "path が str でない"}}
def check_relative_path(path: str) -> dict:
    # 型を先に確認する
    if not isinstance(path, str):
        raise TypeError("path は str で指定してください")

    problems = []
    # 空のパスは参照先が無いので問題にする
    if path == "":
        problems.append("path が空です")

    # 先頭が / または \ なら絶対パス、ドライブ指定も絶対パスとみなす
    if path.startswith(("/", "\\")) or _DRIVE_PATTERN.match(path):
        problems.append(f"path は絶対パスにできません（指定値: {path!r}）")

    # 上位ディレクトリへの移動を表す「..」を含まないことを確かめる
    if ".." in path:
        problems.append(f"path に「..」を含めることはできません（指定値: {path!r}）")

    # NUL 文字はファイル名として扱えないため問題にする
    if "\x00" in path:
        problems.append("path に NUL 文字を含めることはできません")

    return {"ok": not problems, "problems": problems}
