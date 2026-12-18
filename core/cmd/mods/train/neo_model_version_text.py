# 判断: 純粋関数。副作用なし。


# {"責務":"モデルの版番号を「v版番号」の表示文字列（例: v3）にする","処理":"version が int（bool 不可）か、1 以上かを確かめ、「v」を前に付けた文字列を返す","引数":"version: 版番号（1 以上の int）","戻り値":"「v3」の形の str","エラー":"version が int でない（bool を含む）時 TypeError、1 以下の時 ValueError"}
def neo_model_version_text(version: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(version, bool) or not isinstance(version, int):
        raise TypeError("version は int で指定してください")
    # 0 以下の版番号は表示できないので ValueError にする
    if version < 1:
        raise ValueError("version は 1 以上である必要があります")
    return f"v{version}"
