# Neo の配置計画（plan）を日本語の説明文に変換する純粋な関数。表示用の文字列だけを作り、I/O は行わない。標準ライブラリのみ。
# 判断: 各リストの要素数を、その資源に置く層の数とみなす（要素の値は層の番号ではなく、数だけを説明に使う）
# 判断: 必須キーが欠けたら ValueError、型が違ったら TypeError にする。リストの要素は int だけを受け付け、bool は int として扱わない
# 判断: 説明文は「資源の階層」「層の並び」「VRAM に置く層の数」「RAM に置く層の数」「ストレージに置く層の数」の順に改行で区切る
# 判断: 負の要素は層の数として成り立たないので ValueError にする

# 必須キーの一覧。欠けていれば ValueError にする
_REQUIRED_KEYS = ("tier", "layers", "vram", "ram", "storage")


# {"責務":{"plan_text":"配置計画の辞書を、日本語の説明文（改行区切り）に変換する"},
#  "処理":["plan が辞書か確かめる","必須キーが全部あるか確かめ、欠けていれば ValueError にする","tier と layers が文字列か確かめる","vram・ram・storage が int のリストか確かめ、負の要素があれば ValueError にする","各リストの要素数を層の数として説明文を組み立て、改行で連結して返す"],
#  "引数":{"plan":"キー tier（str）・layers（str）・vram（list[int]）・ram（list[int]）・storage（list[int]）を持つ辞書"},
#  "戻り値":{"text":"資源の階層・層の並び・VRAM・RAM・ストレージに置く層の数を書いた日本語の説明文（改行区切り）"},
#  "副作用":"なし（plan の辞書は変えない）",
#  "エラー":{"TypeError":"plan が辞書でない、tier と layers が文字列でない、リストでない、要素が int でない時","ValueError":"必須キーが欠けている時、リストに負の数がある時"},
#  "補足":["空のリストは 0 層として説明する","tier と layers は空文字でも受け付け、そのまま説明文に入れる"]}
def plan_text(plan):
    # 辞書でなければ必須キーを確かめられないので先に止める
    if not isinstance(plan, dict):
        raise TypeError("plan は辞書で指定してください")

    # 欠けている必須キーを名前ごとにまとめて報告する
    missing = [key for key in _REQUIRED_KEYS if key not in plan]
    if missing:
        raise ValueError("plan に必須キーがありません: " + ", ".join(missing))

    # 文字列の項目の型を確かめる
    for key in ("tier", "layers"):
        if not isinstance(plan[key], str):
            raise TypeError(key + " は文字列で指定してください")

    # 三つのリストの型と中身を確かめ、層の数を求める
    counts = {}
    for key in ("vram", "ram", "storage"):
        counts[key] = _layer_count(plan[key], key)

    # 説明文を仕様の順に組み立てる
    lines = [
        "資源の階層: " + plan["tier"],
        "層の並び: " + plan["layers"],
        "VRAM に置く層の数: " + str(counts["vram"]),
        "RAM に置く層の数: " + str(counts["ram"]),
        "ストレージに置く層の数: " + str(counts["storage"]),
    ]
    return "\n".join(lines)


# {"責務":{"_layer_count":"資源のリストを検査し、置く層の数（要素数）を返す"},
#  "処理":["値がリストか確かめる","要素が int（bool を除く）か確かめ、負の数があれば ValueError にする","要素数を返す"],
#  "引数":{"value":"層の番号を並べたリスト（要素は int）","name":"エラー文に出す資源の名前（vram など）"},
#  "戻り値":{"count":"置く層の数（リストの要素数）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"値がリストでない時、要素が int でない時","ValueError":"要素に負の数がある時"},
#  "補足":["空のリストは 0 を返す"]}
def _layer_count(value, name):
    # リストでなければ要素を数えられないので TypeError にする
    if not isinstance(value, list):
        raise TypeError(name + " はリストで指定してください")

    # 要素ごとに型と符号を確かめる（bool は int の一種だが層の番号としては扱わない）
    for item in value:
        if not isinstance(item, int) or isinstance(item, bool):
            raise TypeError(name + " の要素は整数で指定してください")
        if item < 0:
            raise ValueError(name + " の要素は 0 以上で指定してください")

    # 要素数を層の数として返す
    return len(value)
