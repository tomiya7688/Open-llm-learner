# 判断: コア数は 1〜512 の範囲外を ValueError とする（範囲外は検査結果ではなく入力の誤りとみなす）。名前の空（空白のみを含む場合を含む）と 120 文字超は problems に並べて返す。name が str でない、cores が int でない（bool を含む）は TypeError とする。
# コア数の下限と上限
MIN_CORES = 1
MAX_CORES = 512
# 名前の上限文字数
MAX_NAME_LEN = 120


# {"責務": "コア数の型と範囲を検査する（内部用）", "処理": "bool と非 int を先に TypeError にし、次に 1〜512 の範囲外を ValueError にする", "引数": {"cores": "検査するコア数"}, "戻り値": "なし（問題があれば例外を送出する）", "エラー": {"TypeError": "cores が int でない（bool を含む）", "ValueError": "cores が 1〜512 の範囲外"}}
def _check_cores(cores) -> None:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(cores, bool) or not isinstance(cores, int):
        raise TypeError("cores は int で指定してください")
    # 範囲外は入力の誤りなので例外にする
    if cores < MIN_CORES or cores > MAX_CORES:
        raise ValueError(f"cores は {MIN_CORES}〜{MAX_CORES} の範囲で指定してください")


# {"責務": "CPU の名前の問題を一覧にする（内部用）", "処理": "空（空白のみを含む場合を含む）と 120 文字超を確かめ、問題文のリストを作る", "引数": {"name": "検査する CPU の名前（str）"}, "戻り値": "問題文のリスト（問題が無ければ空リスト）", "エラー": {}}
def _name_problems(name: str) -> list:
    problems = []
    # 空（空白のみを含む）を確認する
    if name.strip() == "":
        problems.append("名前が空です")
    # 文字数の上限を確認し、超過した数も示す
    if len(name) > MAX_NAME_LEN:
        problems.append(f"名前は {MAX_NAME_LEN} 文字以下にしてください（現在 {len(name)} 文字）")
    return problems


# {"責務": "CPU のコア数と名前を検査して問題の一覧を返す", "処理": "コア数の型と範囲を先に確かめ、名前の型を確かめてから名前の空と文字数を確かめ、問題を文字列のリストにする", "引数": {"cores": "コア数（int）。1〜512", "name": "CPU の名前（str）。空でなく 120 文字以下"}, "戻り値": "ok（問題が無い時 true）と problems（問題文のリスト）を持つ dict", "エラー": {"TypeError": "cores が int でない（bool を含む）、または name が str でない", "ValueError": "cores が 1〜512 の範囲外"}}
def cpu_name_check(cores: int, name: str) -> dict:
    # コア数を先に検査する（範囲外は例外）
    _check_cores(cores)
    # 名前の型を確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    problems = _name_problems(name)
    # 問題が 1 つも無い時だけ ok にする
    return {"ok": not problems, "problems": problems}
