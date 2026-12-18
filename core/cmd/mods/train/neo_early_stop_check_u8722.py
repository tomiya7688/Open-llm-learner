# 判断: 改善なし回数が忍耐回数以上なら早期停止として problems に載せる。改善なし回数は 0 以上、忍耐回数は 1 以上の int に限る。bool は int として扱わない。
import math


# {"責務": "検証損失の改善なし回数と忍耐回数から早期停止の要否を判定する", "処理": "改善なし回数が忍耐回数以上なら problems に「早期停止」を入れて ok を false にし、未満なら ok を true にする", "引数": {"no_improve": "検証損失の改善なし回数。0 以上の int", "patience": "忍耐回数。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "no_improve または patience が int でない（bool を含む）", "ValueError": "no_improve が負、または patience が 1 未満"}}
def neo_early_stop_check_u8722(no_improve: int, patience: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(no_improve, bool) or not isinstance(no_improve, int):
        raise TypeError("no_improve は int で指定してください")
    if isinstance(patience, bool) or not isinstance(patience, int):
        raise TypeError("patience は int で指定してください")
    # 値の範囲を確認する
    if no_improve < 0:
        raise ValueError("no_improve は 0 以上である必要があります")
    if patience < 1:
        raise ValueError("patience は 1 以上である必要があります")
    # 改善なし回数が忍耐回数に達したら早期停止とする
    if no_improve >= patience:
        return {"ok": False, "problems": ["早期停止"]}
    return {"ok": True, "problems": []}
