# 判断: 優先度は -20〜19 の int を ok とし、範囲外は problems に「優先度の範囲外」を入れる。範囲外は ValueError にせず結果の辞書で返す（仕様どおり）。型違い（bool を含む）は TypeError とする。


# {"責務": "優先度が -20〜19 の範囲内かを確認し、結果を辞書で返す", "処理": "nice を int として確認し、範囲内なら ok を True、範囲外なら problems に「優先度の範囲外」を入れて返す", "引数": {"nice": "優先度の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "nice が int でない（bool を含む）"}}
def neo_nice_level_check(nice: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(nice, bool) or not isinstance(nice, int):
        raise TypeError("nice は int で指定してください")
    # 範囲外は問題として集める
    problems = []
    if nice < -20 or nice > 19:
        problems.append("優先度の範囲外")
    return {"ok": not problems, "problems": problems}
