# 判断: 純粋関数。副作用なし。


# {"責務": "速さの設定と利用可能コア数の組み合わせが有効かを確かめる", "処理": "速さの設定が eco・balanced・fast のいずれかと、コア数が 1 以上の int かを確認し、設定ごとのスレッド上限（eco は 1、balanced は切上げの半分で 1 以上、fast は全部）がコア数を超えないことを確かめる", "引数": {"speed_mode": "速さの設定（文字列）。eco・balanced・fast のいずれか", "cores": "利用可能コア数（int）。1 以上"}, "戻り値": "ok（真偽値）と problems（文字列の一覧）を持つ辞書", "エラー": {"TypeError": "speed_mode が文字列でない、または cores が int でない（bool を含む）", "ValueError": "speed_mode が eco・balanced・fast のいずれでもない、または cores が 1 未満"}}
def neo_speed_mode_threads_check(speed_mode: str, cores: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if not isinstance(speed_mode, str):
        raise TypeError("speed_mode は文字列で指定してください")
    if isinstance(cores, bool) or not isinstance(cores, int):
        raise TypeError("cores は int で指定してください")
    # 値の範囲を確認する
    if speed_mode not in ("eco", "balanced", "fast"):
        raise ValueError("speed_mode は eco・balanced・fast のいずれかである必要があります")
    if cores < 1:
        raise ValueError("cores は 1 以上である必要があります")
    # 設定ごとのスレッド上限を求める（balanced は切上げの半分で 1 以上）
    if speed_mode == "eco":
        limit = 1
    elif speed_mode == "balanced":
        limit = max(1, (cores + 1) // 2)
    else:
        limit = cores
    # 上限がコア数を超えていれば問題にする（上の計算では起こらないが、規則として確かめる）
    problems = []
    if limit > cores:
        problems.append("スレッド上限がコア数を超える")
    return {"ok": not problems, "problems": problems}
