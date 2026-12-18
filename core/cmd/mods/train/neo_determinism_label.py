# 判断: 純粋関数。副作用なし。


# {"責務": "決定性の指定を表示用の文字列にする", "処理": "deterministic が True なら「再現可能（遅くなる場合あり）」、False なら「速さ優先」を返す", "引数": {"deterministic": "決定性の指定。bool"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "deterministic が bool でない"}}
def neo_determinism_label(deterministic: bool) -> str:
    # 型を先に確認する（bool 以外は受け付けない）
    if not isinstance(deterministic, bool):
        raise TypeError("deterministic は bool で指定してください")
    # True と False で表示を分ける
    if deterministic:
        return "再現可能（遅くなる場合あり）"
    return "速さ優先"
