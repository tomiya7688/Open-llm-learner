# 判断: 純粋関数。副作用なし。


# {"責務":"学習と検証の割合が 0.0 より大きく 1.0 未満か検査する","処理":"ratio が float か確かめ、範囲外なら problems に入れる","引数":{"ratio":"学習の割合（float）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"副作用":"なし","エラー":"ratio が float でない時（bool・int を含む）は TypeError"}
def neo_data_split_ratio_check(ratio):
    # 型を先に確認する（bool は float ではないので、ここで拒否される）
    if not isinstance(ratio, float):
        raise TypeError("ratio は float で指定してください")
    # 範囲外（NaN を含む）は problems に入れる
    problems = []
    if not (0.0 < ratio < 1.0):
        problems.append("学習と検証の割合は 0.0 より大きく 1.0 未満にしてください")
    return {"ok": not problems, "problems": problems}
