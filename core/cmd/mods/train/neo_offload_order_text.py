# 判断: 空リストは「退避の順番なし」を返す。空文字・空白だけの要素と str でない要素は ValueError、list 以外は TypeError とする。
# {"責務": "層の退避順を日本語の一行にする", "処理": "層名に 1 から始まる番号を付け、「1. 層A → 2. 層B」の形で連結する。空リストは「退避の順番なし」を返す", "引数": {"layers": "層の名前のリスト。各要素は空でない str"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "layers が list でない", "ValueError": "要素が str でない、または空文字や空白だけの文字列である"}}
def offload_order_line(layers: list) -> str:
    # 型を確認する
    if not isinstance(layers, list):
        raise TypeError("layers は list で指定してください")
    # 層が無い場合は専用の文言を返す
    if not layers:
        return "退避の順番なし"
    parts = []
    for index, name in enumerate(layers, start=1):
        # 各要素は空でない文字列である必要がある
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"{index} 番目の層の名前は空でない str で指定してください")
        parts.append(f"{index}. {name}")
    return " → ".join(parts)
