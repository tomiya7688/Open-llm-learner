# 判断: 前後の空白を除いて空になる文字列は問題にする。200 文字の上限は前後の空白を含む元の文字列で数える（渡された値がそのまま保存されるため）。None や str 以外は TypeError とする。
# 上限の文字数（この長さを超えたら問題にする）
MAX_LENGTH = 200


# {"責務": "文字列が保存できる形かを検査する", "処理": "str 型を確認し、前後の空白を除いて空になるか、元の長さが 200 文字を超えるかを調べて問題を集める", "引数": {"text": "検査する文字列（str）"}, "戻り値": "ok と problems を持つ辞書。problems は問題文のリスト", "エラー": {"TypeError": "text が str でない"}}
def nonempty_str_check(text: str) -> dict:
    # 型を先に確認する（None や数値を文字列として扱わない）
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    problems = []
    # 空白だけの文字列は中身がないのと同じなので問題にする
    # str.strip は半角の空白、タブ、改行に加え全角の空白も削るため、見た目の空を広く判定できる
    if text.strip() == "":
        problems.append("空の文字列です")
    # 長さは元の文字列で数える。空白を削ってから数えると、実際に保存される長さより短く見えてしまう
    if len(text) > MAX_LENGTH:
        problems.append(f"{MAX_LENGTH} 文字を超えています（実際は {len(text)} 文字）")
    # 問題が一つもなければ ok にする。両方の問題が同時に出ることもある（空白だけで 200 文字超など）
    return {"ok": not problems, "problems": problems}
