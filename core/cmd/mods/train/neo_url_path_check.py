# 判断: 空文字は先頭が「/」でないため問題になる。ルート「/」は有効とする。None など str 以外は TypeError。問題は全部集めて返す（途中で止めない）。
import unicodedata


# {"責務": "URL のパスとして使える形かを検査する", "処理": "先頭の /、.. の有無、空白と制御文字の有無を順に調べ、見つかった問題を list に集める", "引数": {"path": "検査する URL のパス文字列"}, "戻り値": "ok（問題なしなら True）と problems（問題の説明の list）を持つ dict", "エラー": {"TypeError": "path が str でない"}}
def check_url_path(path: str) -> dict:
    # 型を先に確認する。bytes や None を文字列として比べないため
    if not isinstance(path, str):
        raise TypeError("path は str で指定してください")
    problems = []
    # 絶対パスの形にする。先頭が / でないと、どこを起点にするか決まらないため
    if not path.startswith("/"):
        problems.append("先頭は / である必要があります")
    # 「..」は親ディレクトリへの移動を表す。パス検査で止めておかないと、公開先の外を指せてしまうため
    # 「..」が名前の一部（a..b）の時も、安全側に倒して問題にする
    if ".." in path:
        problems.append(".. を含めることはできません")
    # 空白と制御文字は、ログや HTML の表示を壊したり、URL の解析を曖昧にしたりするため不可
    # 改行やタブは isspace と Cc の両方に当たるが、問題の数を増やさないように 1 件にまとめる
    if any(ch.isspace() or unicodedata.category(ch) == "Cc" for ch in path):
        problems.append("空白または制御文字を含めることはできません")
    # 問題が 1 件も無い時だけ ok にする
    return {"ok": not problems, "problems": problems}
