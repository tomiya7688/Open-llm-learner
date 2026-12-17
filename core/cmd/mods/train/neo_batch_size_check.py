# 判断: width が int でない（bool を含む）場合は TypeError とする。1〜4096 の範囲外は problems に入れて ok を False にする。2 のべき乗でない値は問題ではなく note に注記し（ok には影響しない）、範囲外の値には注記を付けない。注記がない時は note を空文字にする。
# バッチ幅の下限と上限（両端を含む）
_MIN_WIDTH = 1
_MAX_WIDTH = 4096


# {"責務": "バッチ幅が許可範囲（1〜4096）に入っているかを検査し、2 のべき乗でなければ注記する", "処理": "型を確認し、範囲外は problems に、範囲内で 2 のべき乗でない場合は note に理由を入れて結果の dict を作る", "引数": {"width": "バッチ幅。int（bool は不可）"}, "戻り値": "ok（問題がなければ True）、problems（問題文の一覧）、note（注記文。なければ空文字）を持つ dict", "エラー": {"TypeError": "width が int でない、または bool"}}
def batch_size_check(width: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    _check_width_type(width)
    problems = []
    note = ""
    # 範囲外は問題として記録する（例外にはしない）
    if width < _MIN_WIDTH or width > _MAX_WIDTH:
        problems.append(_out_of_range_message(width))
    # 範囲内で 2 のべき乗でない場合は、問題ではなく注記にする
    elif not _is_power_of_two(width):
        note = _power_of_two_note(width)
    return {"ok": not problems, "problems": problems, "note": note}


# {"責務": "値が 2 のべき乗（1, 2, 4, 8, ...）かを判定する", "処理": "正の値で、かつ 1 を引いた値との論理積が 0 になるかを見る", "引数": {"value": "判定する正の int"}, "戻り値": "2 のべき乗なら True、そうでなければ False", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _is_power_of_two(value: int) -> bool:
    # 2 のべき乗は、ビットが 1 つだけ立っている数である
    return value > 0 and (value & (value - 1)) == 0


# {"責務": "範囲外のバッチ幅に対する問題文を作る", "処理": "許可範囲と指定値を並べた日本語の一文を返す", "引数": {"width": "範囲外だったバッチ幅"}, "戻り値": "問題文の文字列", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _out_of_range_message(width: int) -> str:
    return f"バッチ幅は {_MIN_WIDTH} 以上 {_MAX_WIDTH} 以下にしてください（指定: {width}）"


# {"責務": "2 のべき乗でないバッチ幅に対する注記文を作る", "処理": "指定値が 2 のべき乗でないことと、代表的な候補を並べた一文を返す", "引数": {"width": "注記の対象となるバッチ幅（範囲内の正の int）"}, "戻り値": "注記文の文字列", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _power_of_two_note(width: int) -> str:
    return f"{width} は 2 のべき乗ではありません（8・16・32 などの方が扱いやすい場合があります）"


# {"責務": "width の型が int（bool を除く）であることを確認する", "処理": "bool と int 以外を TypeError で弾く", "引数": {"value": "検査する値"}, "戻り値": "なし（不正なら例外を送出する）", "エラー": {"TypeError": "int でない、または bool"}}
def _check_width_type(value: object) -> None:
    # bool は int の派生型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("width は int で指定してください")
