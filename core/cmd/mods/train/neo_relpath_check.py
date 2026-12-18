# 判断: 相対パスの判定は bool を返す。「/」で始まるもの、「..」を含むものは不可とし、それ以外を ok とする。型違いは TypeError とする。


# {"責務": "相対パスとして安全かを判定する", "処理": "path が / で始まらず、.. を含まないときだけ True を返す", "引数": {"path": "判定する相対パス（str）"}, "戻り値": "安全なら True、そうでなければ False", "エラー": {"TypeError": "path が str でない"}}
def relpath_check(path: str) -> bool:
    # 型を先に確認する
    if not isinstance(path, str):
        raise TypeError("path は str で指定してください")
    # 先頭の / は絶対パスなので不可
    if path.startswith("/"):
        return False
    # 親ディレクトリへの .. を含むものは不可
    if ".." in path:
        return False
    return True
