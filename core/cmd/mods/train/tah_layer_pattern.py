# TAH（適応的ハイブリッド）の層の配置を文字列で読み書きする純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 配置の文字は大文字の M・W・G だけを許す。小文字や他の文字はエラーにする
# 判断: 空白は塊の区切りとして読み飛ばし、塊の中の文字を左から順に層とする（例 "MMMW MMMW MMMG" は 12 層）
# 判断: G が無い配置と最後の層が G でない配置はエラーにせず、has_global と last_is_global で示す
# 判断: default_pattern の戻り値は文字列にし、4 層ごとに空白で区切る（parse_pattern にそのまま渡せる形）
# 判断: default_pattern の W は、MMMW の 4 番目（0 始まりで 3, 7, 11 ... 番目）の層とする

_LAYER_KINDS = ("M", "W", "G")
_BLOCK = "MMMW"
_BLOCK_SIZE = 4


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"parse_pattern":"空白で区切られた層の配置文字列を、層の一覧と要約に変換する"},
#  "処理":["文字列か確かめる","空白で塊に分ける","塊の中の文字を順に読み、M・W・G 以外はエラーにする","層の一覧、G の有無、最後の層が G かを求める"],
#  "引数":{"text":"層の配置の文字列（例 \"MMMW MMMW MMMG\"）"},
#  "戻り値":{"layers":"層の種類 M・W・G の一覧","count":"層の数","has_global":"G が一つ以上あるか","last_is_global":"最後の層が G か"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"text が文字列でない時","ValueError":"空の配置、または M・W・G 以外の文字がある時"},
#  "補足":["G が無くても、最後が G でなくてもエラーにしない"]}
def parse_pattern(text):
    if not isinstance(text, str):
        raise TypeError("層の配置は文字列で指定してください")

    # 空白で塊に分け、塊の中の文字を層として順に並べる
    chunks = text.split()
    if not chunks:
        raise ValueError("層の配置が空です。M・W・G を一つ以上指定してください")

    layers = []
    for chunk in chunks:
        for ch in chunk:
            if ch not in _LAYER_KINDS:
                raise ValueError("層の配置に使えない文字 '" + ch + "' があります。使えるのは M・W・G だけです")
            layers.append(ch)

    return {
        "layers": layers,
        "count": len(layers),
        "has_global": "G" in layers,
        "last_is_global": layers[-1] == "G",
    }


# {"責務":{"default_pattern":"既定の配置 MMMW の繰り返しを n_layers 個並べ、最後の層を G にした文字列を作る"},
#  "処理":["整数で 1 以上か確かめる","MMMW を繰り返して n_layers 個の層を作る","最後の層を G に置き換える","4 層ごとに空白で区切って文字列にする"],
#  "引数":{"n_layers":"層の数（1 以上の整数）"},
#  "戻り値":"既定の配置の文字列（例 default_pattern(8) は \"MMMW MMMG\"）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"n_layers が整数でない時（bool を含む）","ValueError":"n_layers が 1 未満の時"},
#  "補足":["n_layers が 1 の時は \"G\" だけになる"]}
def default_pattern(n_layers):
    if not _is_int(n_layers):
        raise TypeError("n_layers は整数で指定してください")
    if n_layers < 1:
        raise ValueError("n_layers は 1 以上で指定してください")

    # MMMW の繰り返しで層を作る（4 番目の層だけが W）
    layers = [_BLOCK[i % _BLOCK_SIZE] for i in range(n_layers)]
    # 最後の層は全体注意（G）にする
    layers[-1] = "G"

    groups = ["".join(layers[i:i + _BLOCK_SIZE]) for i in range(0, n_layers, _BLOCK_SIZE)]
    return " ".join(groups)
