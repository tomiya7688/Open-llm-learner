# Neo の設定の辞書を正規化する純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 許す鍵は tier・layers・mode・cpu_count・checkpoint_every・max_checkpoints の 6 つに限る。それ以外の鍵は ValueError にする
# 判断: tier と mode は空の文字列を不正とみなし ValueError にする
# 判断: layers は空の文字列を許す（空の並びは neo_composition_check が判定する）
# 判断: cpu_count・checkpoint_every・max_checkpoints は 1 以上の int とする
# 判断: 与えられない鍵は既定値で補う。引数の辞書は書き換えず、新しい辞書を返す
# 判断: 値の内容（tier の綴りや層の文字）は、ここでは確かめない

# 判断: 各鍵の型・既定値・最小値の定義。種別は "str" か "int" とする
_SCHEMA = {
    "tier": {"kind": "str", "default": "cpu_only", "minimum": None},
    "layers": {"kind": "str", "default": "MMMW MMMG", "minimum": None},
    "mode": {"kind": "str", "default": "idle", "minimum": None},
    "cpu_count": {"kind": "int", "default": 4, "minimum": 1},
    "checkpoint_every": {"kind": "int", "default": 100, "minimum": 1},
    "max_checkpoints": {"kind": "int", "default": 5, "minimum": 1},
}


# {"責務":{"_check_value":"1 つの設定値の型と最小値を確かめる"},
#  "処理":["種別が str の鍵は、文字列か確かめる。空を許さない鍵は空を除く","種別が int の鍵は、bool を除いた int か確かめる","最小値があれば、それより小さい時は ValueError にする"],
#  "引数":{"key":"エラー文に出す鍵の名前","value":"確かめる値","spec":"_SCHEMA の 1 鍵分の定義"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"値の型が種別と違う時（bool を int とみなさない）","ValueError":"空の文字列を許さない鍵が空の時、または最小値より小さい時"},
#  "補足":["normalize の値の確認に使う"]}
def _check_value(key: str, value, spec: dict) -> None:
    # 文字列の鍵
    if spec["kind"] == "str":
        if not isinstance(value, str):
            raise TypeError(key + " は文字列で指定してください")
        # tier と mode は空では意味がない
        if key in ("tier", "mode") and value == "":
            raise ValueError(key + " は空にできません")
        return

    # 整数の鍵。bool は int の一種だが設定値としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(key + " は整数で指定してください")
    if value < spec["minimum"]:
        raise ValueError(key + " は " + str(spec["minimum"]) + " 以上で指定してください")


# {"責務":{"normalize":"設定の辞書の鍵と型を確かめ、既定値を補った新しい辞書を返す"},
#  "処理":["config が辞書か確かめる","許さない鍵があれば ValueError にする","与えられた鍵の値の型と範囲を確かめる","与えられない鍵は既定値で補う","補った内容を新しい辞書にまとめて返す"],
#  "引数":{"config":"利用者が渡す設定の辞書。鍵は _SCHEMA の 6 つのいずれか"},
#  "戻り値":{"normalized":"全 6 鍵を持つ新しい辞書。与えられた値か既定値が入る"},
#  "副作用":"なし（引数の config は変えない）",
#  "エラー":{"TypeError":"config が辞書でない時、または値の型が違う時（bool を int とみなさない）","ValueError":"許さない鍵がある時、値が範囲外の時、tier・mode が空の時"},
#  "補足":["空の辞書を渡すと、既定値だけの辞書を返す"]}
def normalize(config: dict) -> dict:
    # 設定は辞書で受け取る
    if not isinstance(config, dict):
        raise TypeError("config は辞書で指定してください")

    # 許さない鍵が無いか確かめる
    for key in config:
        if key not in _SCHEMA:
            raise ValueError("許されない鍵です: " + repr(key))

    # 新しい辞書に、既定値を置いてから与えられた値で上書きする。引数は変えない
    normalized = {}
    for key, spec in _SCHEMA.items():
        if key in config:
            _check_value(key, config[key], spec)
            normalized[key] = config[key]
        else:
            normalized[key] = spec["default"]
    return normalized
