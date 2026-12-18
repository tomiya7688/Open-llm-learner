# 判断: 空の判定は空文字（長さ 0）だけを対象にし、空白のみの文字列は値ありとして扱う（仕様に空白の扱いの記載がないため）。型違い（bool を含む）は TypeError とする。


# {"責務": "API キーが設定されているかを判定する", "処理": "key が None でなく、かつ空文字でなければ True を返す", "引数": {"key": "API キーの文字列、または None"}, "戻り値": "設定されていれば True、None または空文字なら False", "エラー": {"TypeError": "key が str でも None でもない"}}
def neo_api_key_present_check(key: str | None) -> bool:
    # None は未設定として扱う
    if key is None:
        return False
    # 文字列以外は型違いとして拒否する（bool も str ではないため拒否される）
    if not isinstance(key, str):
        raise TypeError("key は str または None で指定してください")
    # 空文字でなければ設定済みとする
    return key != ""
