# 判断: 純粋関数。副作用なし。


# {"責務": "利用の方式ごとに、使うコア数が許される範囲にあるかを確かめる", "処理": "light は 2 以下、balanced は全体の半分以下、full は全体以下かを比べ、外れたら理由の文を入れる", "引数": {"mode": "利用の方式（str、light・balanced・full のどれか）", "cores": "使うコア数（int 1 以上）", "total": "全体のコア数（int 1 以上）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]}", "エラー": {"TypeError": "mode が str 以外、cores・total が int 以外（bool を含む）", "ValueError": "mode が 3 つの方式以外、cores・total が 1 未満"}}
def neo_chat_mode_cores_check(mode: str, cores: int, total: int) -> dict:
    # 型は先に確かめ、bool を int の値として通さない
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    if not isinstance(cores, int) or isinstance(cores, bool):
        raise TypeError("cores は int で指定してください")
    if not isinstance(total, int) or isinstance(total, bool):
        raise TypeError("total は int で指定してください")
    if mode not in ("light", "balanced", "full"):
        raise ValueError("mode は light・balanced・full のどれかにしてください")
    if cores < 1 or total < 1:
        raise ValueError("cores と total は 1 以上にしてください")
    # 半分の比較は割り算を使わず、cores * 2 と total で行う
    if mode == "light":
        limit_ok = cores <= 2
        reason = "軽量の方式は 2 コア以下にする"
    elif mode == "balanced":
        limit_ok = cores * 2 <= total
        reason = "標準の方式は全体の半分以下にする"
    else:
        limit_ok = cores <= total
        reason = "全力の方式は全体以下にする"
    if limit_ok:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": [reason]}
