# 判断: 純粋関数。副作用なし。


# {"責務": "利用の方式を表示用の名前にする", "処理": "str を確かめ、light・balanced・full をそれぞれ「軽量」「標準」「全力」にする", "引数": {"mode": "利用の方式（str、light・balanced・full のどれか）"}, "戻り値": "表示名（str）", "エラー": {"TypeError": "str 以外", "ValueError": "上の 3 つ以外の文字列"}}
def neo_chat_mode_label(mode: str) -> str:
    # 型が違う時は、文字列の比較に進まず型エラーにする
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    labels = {"light": "軽量", "balanced": "標準", "full": "全力"}
    if mode not in labels:
        raise ValueError("mode は light・balanced・full のどれかにしてください")
    return labels[mode]
