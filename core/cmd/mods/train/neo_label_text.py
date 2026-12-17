# 判断: ラベルは前後の空白を取り除いて使い、取り除いた結果が空ならラベル無しとみなして値だけを返す。値は加工せずそのまま使う。ラベルか値が str 以外なら TypeError とし、bool も str ではないため同じく扱う。


# {"責務": "ラベルと値から「ラベル: 値」の一行を作る", "処理": "両方の型を確認し、ラベルの前後の空白を除いて空かを調べる。空なら値だけを返し、空でなければ「ラベル: 値」の形に連結する", "引数": {"label": "表示するラベルの文字列。空または空白だけなら値だけを返す", "value": "表示する値の文字列。加工せずそのまま使う"}, "戻り値": "表示用の一行の文字列", "エラー": {"TypeError": "label または value が str でない"}}
def make_label_text(label: str, value: str) -> str:
    # 型を先に確認する（どちらか一方でも違えば拒否する）
    if not isinstance(label, str):
        raise TypeError("label は str で指定してください")
    if not isinstance(value, str):
        raise TypeError("value は str で指定してください")

    # ラベルの前後の空白を除き、空なら値だけを表示する
    clean_label = label.strip()
    if clean_label == "":
        return value

    # 「ラベル: 値」の形に連結する（区切りは全角ではなく半角のコロンと空白）
    return f"{clean_label}: {value}"
