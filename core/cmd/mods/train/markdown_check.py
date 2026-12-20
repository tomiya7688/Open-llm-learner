"""チャット表示で壊れやすい Markdown の箇所を検査する純粋関数。

標準ライブラリのみを使い、入力文字列以外に副作用を持たない。
"""

# 検査対象のコードブロック区切り（行頭の三連バッククォート）。
_FENCE = "```"


# {
#   "責務": "Markdown 文字列のうち、チャット表示で崩れやすい箇所（未閉のコードブロック、列数が揃わない表）を検出する。",
#   "処理": "行単位で走査し、行頭の ``` の数が奇数ならコードブロック未閉と判定する。コードブロックの外で、| で始まる連続行を表としてまとめ、各行の | の数が先頭行と異なる行を列挙する。行番号は 1 始まり。",
#   "引数": {
#     "text": "検査する Markdown 文字列。str 型であること。"
#   },
#   "戻り値": {
#     "ok": "エラーが 1 件も無ければ True。",
#     "errors": "日本語のエラーメッセージのリスト。検出順に並ぶ。"
#   },
#   "副作用": "なし。引数を変更せず、外部へ入出力しない。",
#   "エラー": "text が str でない場合は ValueError を送出する。",
#   "補足": "表の列数は | の個数で数える。エスケープされた \\| や、コードブロック内の | 行は区別せず扱う（コードブロック内の行は表として検査しない）。"
# }
def check_markdown(text: str) -> dict:
    # 入力型の検査。str 以外は受け付けない。
    if not isinstance(text, str):
        raise ValueError("text は str である必要があります")

    errors = []
    lines = text.splitlines()

    # 行頭の ``` の数を数える。前後の空白は無視する。
    fence_count = 0
    # コードブロックの内側かどうかを行ごとに記録する。
    in_code = []
    inside = False
    for line in lines:
        is_fence = line.lstrip().startswith(_FENCE)
        if is_fence:
            fence_count += 1
            # 区切り行そのものはコードブロックの外側として扱う。
            in_code.append(False)
            inside = not inside
        else:
            in_code.append(inside)

    if fence_count % 2 == 1:
        errors.append("コードブロックが閉じていません")

    # コードブロック外で、| で始まる連続行を表としてまとめて列数を検査する。
    run_start = None
    run_expected = None
    for index, line in enumerate(lines):
        is_table_line = (not in_code[index]) and line.lstrip().startswith("|")
        if is_table_line:
            pipes = line.count("|")
            if run_start is None:
                # 表の開始行。この行の列数を基準にする。
                run_start = index
                run_expected = pipes
            elif pipes != run_expected:
                errors.append(f"表の列数が合いません（行 {index + 1}）")
        else:
            # 表の連続が途切れたので、次の表に備えて状態を戻す。
            run_start = None
            run_expected = None

    return {"ok": not errors, "errors": errors}
