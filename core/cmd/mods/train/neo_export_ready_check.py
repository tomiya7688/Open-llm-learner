# 判断: 純粋関数。副作用なし。

# {"責務": "書き出しの前提が全部そろっているかを確かめる", "処理": "重み・設定・語彙の 3 つの真偽値を順番に見て、False のものを problems に順番どおり入れる", "引数": {"weights_ready": "重みの準備が済んでいるか（bool）", "config_ready": "設定の準備が済んでいるか（bool）", "vocab_ready": "語彙の準備が済んでいるか（bool）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書。全部 True なら ok は True で problems は空", "エラー": {"TypeError": "いずれかの引数が bool でない"}}
def neo_export_ready_check(weights_ready: bool, config_ready: bool, vocab_ready: bool) -> dict:
    # 型を先に確認する（bool のみ受け付ける）
    for name, value in (
        ("weights_ready", weights_ready),
        ("config_ready", config_ready),
        ("vocab_ready", vocab_ready),
    ):
        if not isinstance(value, bool):
            raise TypeError(f"{name} は bool で指定してください")
    # 順番（重み・設定・語彙）どおりに、足りないものを列挙する
    problems = []
    if not weights_ready:
        problems.append("重みが未準備")
    if not config_ready:
        problems.append("設定が未準備")
    if not vocab_ready:
        problems.append("語彙が未準備")
    return {"ok": not problems, "problems": problems}
