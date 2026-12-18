# 判断: 純粋関数。副作用なし。


# {"責務": "CUDA の有無を表示用の一行にする", "処理": "cuda_available が True なら「CUDA 利用可」、False なら「CPU で実行」を返す", "引数": {"cuda_available": "CUDA が使えるかを表す bool"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "cuda_available が bool でない（int の 1 や 0 も含む）"}}
def cuda_available_label(cuda_available: bool) -> str:
    # 型を先に確認する（int は bool として扱わない）
    if not isinstance(cuda_available, bool):
        raise TypeError("cuda_available は bool で指定してください")
    # True なら GPU の利用、False なら CPU での実行を示す
    if cuda_available:
        return "CUDA 利用可"
    return "CPU で実行"
