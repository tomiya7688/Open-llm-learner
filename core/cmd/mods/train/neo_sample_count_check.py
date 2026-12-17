# 判断: count が int でない（bool を含む）場合は TypeError とする。範囲（1〜10000000）外は例外にせず、problems に理由を入れて ok を False にする（検査結果の形を保つため）。problems が空の時だけ ok は True になる。
# サンプル数の下限と上限（両端を含む）
_MIN_COUNT = 1
_MAX_COUNT = 10_000_000


# {"責務": "サンプル数が許可範囲（1〜10000000）に入っているかを検査する", "処理": "型を確認し、範囲外なら理由を problems に入れて結果の dict を作る", "引数": {"count": "サンプル数。int（bool は不可）"}, "戻り値": "ok（問題がなければ True）と problems（問題文の一覧）を持つ dict", "エラー": {"TypeError": "count が int でない、または bool"}}
def sample_count_check(count: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    _check_count_type(count)
    problems = []
    # 範囲外は問題として記録する（例外にはしない）
    if count < _MIN_COUNT or count > _MAX_COUNT:
        problems.append(_out_of_range_message(count))
    return {"ok": not problems, "problems": problems}


# {"責務": "範囲外のサンプル数に対する問題文を作る", "処理": "許可範囲と指定値を桁区切りで並べた日本語の一文を返す", "引数": {"count": "範囲外だったサンプル数"}, "戻り値": "問題文の文字列", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _out_of_range_message(count: int) -> str:
    return (
        f"サンプル数は {_MIN_COUNT:,} 以上 {_MAX_COUNT:,} 以下にしてください"
        f"（指定: {count:,}）"
    )


# {"責務": "count の型が int（bool を除く）であることを確認する", "処理": "bool と int 以外を TypeError で弾く", "引数": {"value": "検査する値"}, "戻り値": "なし（不正なら例外を送出する）", "エラー": {"TypeError": "int でない、または bool"}}
def _check_count_type(value: object) -> None:
    # bool は int の派生型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("count は int で指定してください")
