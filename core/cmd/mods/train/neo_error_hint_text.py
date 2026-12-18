# 判断: 純粋関数。副作用なし。エラーの種類を利用者向けの短い説明にする。


# エラーの種類と説明文の対応
_HINT_TEXTS = {
    "memory": "メモリ不足",
    "disk": "空き容量不足",
    "network": "通信エラー",
    "gpu": "GPU エラー",
}


# {"責務": "エラーの種類を利用者向けの短い説明文にする", "処理": "str 型を確認する。memory・disk・network・gpu を「メモリ不足」「空き容量不足」「通信エラー」「GPU エラー」に変える。それ以外の文字列は ValueError にする", "引数": {"kind": "エラーの種類（str。memory・disk・network・gpu のいずれか）"}, "戻り値": "利用者向けの説明文（str）", "エラー": {"TypeError": "kind が str でない（bool を含む）", "ValueError": "kind が memory・disk・network・gpu 以外"}}
def neo_error_hint_text(kind: str) -> str:
    # 型を先に確認する（bool や数値は受け付けない）
    if isinstance(kind, bool) or not isinstance(kind, str):
        raise TypeError("kind は str で指定してください")
    # 対応表にない種類は説明文を作れないので拒否する
    if kind not in _HINT_TEXTS:
        raise ValueError("kind は memory・disk・network・gpu のいずれかにしてください")
    return _HINT_TEXTS[kind]
