# 判断: 向きは「min」「max」の 2 値だけを許可する。大文字小文字と前後の空白は区別し、str 以外は TypeError、他の文字列は ok:false として返す。
# {"責務": "最良の向き（min か max）が正しいかを検査する", "処理": "mode が str か確認し、「min」か「max」なら ok:true、他なら ok:false と問題文を返す", "引数": {"mode": "最良の向き。str"}, "戻り値": "ok（bool）と problems（list）を持つ dict", "エラー": {"TypeError": "mode が str でない"}}
def neo_best_metric_mode_check(mode: str) -> dict:
    # 型を先に確認する（str 以外は検査対象にしない）
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 許可された向きかを確認する
    if mode in ("min", "max"):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["向きは min か max"]}
