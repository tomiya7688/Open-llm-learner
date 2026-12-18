# 判断: 純粋関数。副作用なし。


# {"責務": "学習が要求中に全力の方式を使うと学習と争うかを確かめる", "処理": "mode を確かめ、学習が要求中で full なら問題「学習と争う」を入れ、それ以外は ok にする", "引数": {"mode": "利用の方式（str、light・balanced・full のどれか）", "training_requested": "学習が要求中かどうか（bool）"}, "戻り値": "{\"ok\": bool, \"problems\": [str]}", "エラー": {"TypeError": "mode が str 以外、training_requested が bool 以外", "ValueError": "mode が 3 つの方式以外"}}
def neo_chat_mode_yield_check(mode: str, training_requested: bool) -> dict:
    # 型は先に確かめる。bool 以外は 1 や 0 でも型エラーにする
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    if not isinstance(training_requested, bool):
        raise TypeError("training_requested は bool で指定してください")
    if mode not in ("light", "balanced", "full"):
        raise ValueError("mode は light・balanced・full のどれかにしてください")
    if training_requested and mode == "full":
        return {"ok": False, "problems": ["学習と争う"]}
    return {"ok": True, "problems": []}
