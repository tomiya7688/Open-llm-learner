# 判断: 空文字・長さ違い・先頭の # 無し・16 進以外の文字は例外にせず problems に入れて返す。大文字小文字は両方可。前後の空白は許さない。
HEX_DIGITS = "0123456789abcdefABCDEF"


# {"責務": "色の文字列が #RRGGBB 形式かを検査する", "処理": "型を確認し、長さ・先頭の #・16 進数の各項目を確かめて問題を集める", "引数": {"color": "検査する色。例 #1A2b3C の形の str"}, "戻り値": {"ok": "問題が無ければ True", "problems": "見つかった問題の日本語の一覧（問題が無ければ空）"}, "エラー": {"TypeError": "color が str でない場合（bool を含む）"}}
def check_color_hex(color: str) -> dict:
    # 型を先に確認する（None や数値を文字列として扱わない）
    if not isinstance(color, str):
        raise TypeError("color は str で指定してください")
    problems = []
    # 長さは先頭の # を含めて 7 文字（#RRGGBB）であることを確かめる
    if len(color) != 7:
        problems.append("長さは 7 文字（#RRGGBB）である必要があります")
    # 先頭が # かどうかを見る。空文字では両方の問題が出るが、どちらも事実なので残す
    if color[:1] != "#":
        problems.append("先頭は # である必要があります")
    # 先頭の 1 文字を除いた部分が 16 進数かを確かめる
    # isalnum や isdigit は全角数字などを通すため使わず、許す文字を明示した文字列で判定する
    body = color[1:]
    if any(ch not in HEX_DIGITS for ch in body):
        problems.append("16 進数（0-9, A-F）のみ使えます")
    # 問題が 1 つも無いときだけ ok を True にする
    return {"ok": not problems, "problems": problems}
