# 判断: bits が int でない（bool を含む）場合は TypeError とする。許可外の int（0・負・3・64 など）は例外にせず、problems に理由を入れて ok を False にする。problems が空の時だけ ok は True になる。
# 許可されるビット数（量子化の種類に対応する値のみ）
_ALLOWED_BITS = (4, 8, 16, 32)


# {"責務": "量子化のビット数が許可された値（4・8・16・32）かを検査する", "処理": "型を確認し、許可リストに含まれるかを判定して、問題の一覧を作る", "引数": {"bits": "量子化のビット数。int（bool は不可）"}, "戻り値": "ok（問題がなければ True）、bits（入力値）、problems（問題文の一覧）を持つ dict", "エラー": {"TypeError": "bits が int でない、または bool"}}
def quant_bits_check(bits: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    _check_bits_type(bits)
    problems = []
    # 許可リストに含まれない値は問題として記録する（例外にはしない）
    if bits not in _ALLOWED_BITS:
        problems.append(_not_allowed_message(bits))
    return {"ok": not problems, "bits": bits, "problems": problems}


# {"責務": "許可されるビット数を「4・8・16・32」の表示文字列にする", "処理": "許可リストを中点区切りでつなぐ", "引数": {}, "戻り値": "許可値の表示文字列", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _allowed_text() -> str:
    # 表示用に、許可値を中点（・）で区切る
    return "・".join(str(value) for value in _ALLOWED_BITS)


# {"責務": "許可外のビット数に対する問題文を作る", "処理": "指定された値と許可値の一覧を並べた日本語の一文を返す", "引数": {"bits": "許可されなかったビット数"}, "戻り値": "問題文の文字列", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _not_allowed_message(bits: int) -> str:
    return f"bits は {_allowed_text()} のいずれかにしてください（指定: {bits}）"


# {"責務": "bits の型が int（bool を除く）であることを確認する", "処理": "bool と int 以外を TypeError で弾く", "引数": {"value": "検査する値"}, "戻り値": "なし（不正なら例外を送出する）", "エラー": {"TypeError": "int でない、または bool"}}
def _check_bits_type(value: object) -> None:
    # bool は int の派生型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("bits は int で指定してください")
