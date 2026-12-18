# 判断: 純粋関数。副作用なし。
# 補足: パラメータ数が上限以下なら ok、超えたら問題を1件返す。bool は int として扱わず TypeError とする。

# {"責務":"パラメータ数が上限以下かを検査する","処理":"両方の型と 1 以上かを確かめ、パラメータ数が上限を超えるかで ok か problems を決める","引数":{"params":"パラメータ数。1 以上の int（bool 不可）","limit":"上限。1 以上の int（bool 不可）"},"戻り値":{"ok":"上限以下なら true","problems":"超えた時だけ「パラメータ数が多すぎる」を入れた list"},"エラー":"型が int でない（bool を含む）時は TypeError、1 未満の時は ValueError"}
def neo_model_param_check(params: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    for name, value in (("params", params), ("limit", limit)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    if params < 1 or limit < 1:
        raise ValueError("params と limit は 1 以上で指定してください")

    # 上限を超えた時だけ問題を記録する
    if params > limit:
        return {"ok": False, "problems": ["パラメータ数が多すぎる"]}
    return {"ok": True, "problems": []}
