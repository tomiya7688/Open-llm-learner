# TAH の層ごとの KV（鍵と値）の記憶量をバイトで見積る純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 1 層あたりの合計は切り上げて整数バイトにする（精度 4bit と 8bit の組み合わせで 1.5 バイトになるため）
# 判断: W 層の窓は min(窓, 文脈長) で数える（文脈より長い窓は意味が無いため）
# 判断: M 層の状態は文脈長に依らず、頭の数 × 次元 × 次元 × state_dtype_bytes とする（引数の既定値は 4）
# 判断: 層の一覧が空の時は、見積る対象が無いため ValueError にする

_KINDS = ("M", "W", "G")
_BITS = (4, 8, 16)


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_check_nonneg_int":"値が負でない整数か確かめる"},
#  "引数":{"name":"エラーに出す引数名","value":"確かめる値"},
#  "戻り値":"なし（不正なら例外を投げる）",
#  "エラー":{"TypeError":"整数でない時","ValueError":"負の値の時"}}
def _check_nonneg_int(name, value):
    if not _is_int(value):
        raise TypeError(name + " は整数で指定してください")
    if value < 0:
        raise ValueError(name + " は負でない値で指定してください")


# {"責務":{"_check_bits":"ビット数が 4・8・16 のいずれかか確かめる"},
#  "引数":{"name":"エラーに出す引数名","value":"確かめる値"},
#  "戻り値":"なし（不正なら例外を投げる）",
#  "エラー":{"TypeError":"整数でない時","ValueError":"4・8・16 以外の時"}}
def _check_bits(name, value):
    if not _is_int(value):
        raise TypeError(name + " は整数で指定してください")
    if value not in _BITS:
        raise ValueError(name + " は 4・8・16 のいずれかで指定してください")


# {"責務":{"_ceil_bytes":"ビット数の合計を、切り上げて整数バイトにする"},
#  "引数":{"bits":"ビット数の合計（0 以上の整数）"},
#  "戻り値":"バイト数（切り上げ）"}
def _ceil_bytes(bits):
    return -(-bits // 8)


# {"責務":{"kv_bytes":"層の並びと文脈長から、KV の記憶量をバイトで見積る"},
#  "処理":["層の一覧が空でなく M・W・G だけか確かめる","数値と精度の引数を確かめる","層ごとに記憶量を求め、種類ごとに足す","合計を求めて返す"],
#  "引数":{"layers":"層の種類 M・W・G の一覧（リストまたはタプル）","context":"文脈長","window":"窓の大きさ（W 層で使う）","heads":"頭の数","head_dim":"頭の次元","key_bits":"鍵の精度（4・8・16）","value_bits":"値の精度（4・8・16）","state_dtype_bytes":"M 層の状態 1 要素のバイト数（既定 4）"},
#  "戻り値":{"total":"全層の合計バイト","per_type":{"M":"M 層の合計","W":"W 層の合計","G":"G 層の合計"}},
#  "副作用":"なし",
#  "エラー":{"TypeError":"layers が一覧でない時、または要素が文字列でない時、整数の引数が整数でない時","ValueError":"層が空・M/W/G 以外の時、負の値の時、bits が 4・8・16 以外の時"},
#  "補足":["W 層は min(window, context) × heads × head_dim × (key_bits + value_bits) ビット","G 層は context × heads × head_dim × (key_bits + value_bits) ビット","M 層は heads × head_dim × head_dim × state_dtype_bytes バイト（文脈長に依らない）"]}
def kv_bytes(layers, context, window, heads, head_dim, key_bits, value_bits, state_dtype_bytes=4):
    if not isinstance(layers, (list, tuple)):
        raise TypeError("layers は M・W・G の一覧（リストまたはタプル）で指定してください")
    if len(layers) == 0:
        raise ValueError("層が一つもありません。見積る層を一つ以上指定してください")
    for kind in layers:
        if not isinstance(kind, str):
            raise TypeError("層の種類は文字列で指定してください")
        if kind not in _KINDS:
            raise ValueError("層の種類 '" + kind + "' は使えません。使えるのは M・W・G だけです")

    _check_nonneg_int("context", context)
    _check_nonneg_int("window", window)
    _check_nonneg_int("heads", heads)
    _check_nonneg_int("head_dim", head_dim)
    _check_nonneg_int("state_dtype_bytes", state_dtype_bytes)
    _check_bits("key_bits", key_bits)
    _check_bits("value_bits", value_bits)

    # 1 トークン（または 1 状態）あたりの要素数と、鍵と値の合計ビット数
    elements = heads * head_dim
    bits = key_bits + value_bits
    per_type = {"M": 0, "W": 0, "G": 0}

    # 層ごとに記憶量を求め、種類ごとに足す
    for kind in layers:
        if kind == "M":
            size = heads * head_dim * head_dim * state_dtype_bytes
        elif kind == "W":
            size = _ceil_bytes(min(window, context) * elements * bits)
        else:
            size = _ceil_bytes(context * elements * bits)
        per_type[kind] += size

    return {"total": sum(per_type.values()), "per_type": per_type}
