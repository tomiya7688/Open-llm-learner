# Neo の構造の署名（層の並びと次元などを 1 つの文字列にまとめたもの）を作る純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 層の並びは、空白（空白文字の全部）を除いた文字列にする。並びの順は変えない
# 判断: 層の並びに ";" か "=" が入る時は、署名の解析を壊すため ValueError にする
# 判断: 形式は "layers=<層の並び>;dim=<>;heads=<>;head_dim=<>;vocab=<>" の固定の順とする

# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["signature の次元などの確認に使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、次元や語彙数としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"signature":"層の並びと次元・ヘッド数・ヘッドの次元・語彙数から、構造の署名文字列を作る"},
#  "処理":["layers が文字列か確かめる","layers から空白を除き、空なら ValueError にする","layers に ; か = が無いか確かめる","dim・heads・head_dim・vocab の型と値を確かめる","固定の形式 layers=…;dim=…;heads=…;head_dim=…;vocab=… に並べて返す"],
#  "引数":{"layers":"層の並び（例: 層の名前を , で区切った文字列）","dim":"次元（1 以上の整数）","heads":"ヘッド数（1 以上の整数）","head_dim":"ヘッドの次元（1 以上の整数）","vocab":"語彙数（1 以上の整数）"},
#  "戻り値":{"signature":"layers=<層の並び>;dim=<>;heads=<>;head_dim=<>;vocab=<> の形式の文字列"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"layers が文字列でない、または数値が int でない時（bool を含む）","ValueError":"layers が空（空白のみを含む）、layers に ; か = がある、数値が 1 未満の時"},
#  "補足":["層の順序は構造に効くため、並べ替えは行わない"]}
def signature(layers: str, dim: int, heads: int, head_dim: int, vocab: int) -> str:
    # 層の並びは文字列でなければならない
    if not isinstance(layers, str):
        raise TypeError("layers は文字列で指定してください")

    # 空白を除いた並びを作る（空白文字の種類は問わない）
    cleaned = "".join(layers.split())
    if cleaned == "":
        raise ValueError("layers は空にできません")

    # 区切り文字が入ると、後の解析が壊れるので弾く
    if ";" in cleaned or "=" in cleaned:
        raise ValueError("layers に ; と = は使えません")

    # 次元などの型と値を確かめる
    _check_int("dim", dim, 1)
    _check_int("heads", heads, 1)
    _check_int("head_dim", head_dim, 1)
    _check_int("vocab", vocab, 1)

    # 固定の順で並べる
    return (
        "layers=" + cleaned
        + ";dim=" + str(dim)
        + ";heads=" + str(heads)
        + ";head_dim=" + str(head_dim)
        + ";vocab=" + str(vocab)
    )
