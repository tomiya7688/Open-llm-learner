# 判断: 純粋関数。副作用なし。


# {"責務": "利用するコア数を日本語の一行にする", "処理": "cores が 1 なら「1 コアのみ」、2 以上なら「N コア使用」の形で返す", "引数": {"cores": "利用するコア数。1 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "cores が int でない（bool を含む）", "ValueError": "cores が 1 未満"}}
def cpu_cores_text(cores: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(cores, bool) or not isinstance(cores, int):
        raise TypeError("cores は int で指定してください")
    # 値の範囲を確認する（1 以上）
    if cores < 1:
        raise ValueError("cores は 1 以上である必要があります")
    # 1 コアだけの場合は専用の言い方にする
    if cores == 1:
        return "1 コアのみ"
    return f"{cores} コア使用"
