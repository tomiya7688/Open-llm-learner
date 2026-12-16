# 層の連番シャードの番号付けと計画（U4901）。層の名前と各層のバイト数を受け取り、推論の通り道の順に連番を振る。
# 外部接続・GPU・ファイルの読み書きは行わない（計画だけを返す純粋な関数にして、試験を固定する）。
# 設計書 docs/design/layer-shards.md の「2. ファイル構成」「9. 実装の単位」に対応する。
# {"責務":{"module":"層の名前とバイト数の列から、通り道の順の連番と上限超えの分割を計画する"},
#  "処理":["入力の形と値を検査する","層を順番どおりに 1 つずつ見る","上限を超える層は同じ層の中で等しく分けて連番を振る","番号は 00001 から 5 桁ゼロ埋めで付ける"],
#  "補足":["設計書に無い値（ファイルの拡張子、上限が無い時の扱い）は、この先頭コメントの判断で仮に決める",
#         "拡張子は設計書の例に合わせて safetensors とする",
#         "上限（max_bytes）を None にすると、層を分けずに 1 層 1 シャードにする",
#         "1 層を分けた時の各部分は、バイト数が等しくなるように割る。余りは先頭の部分から 1 バイトずつ足す",
#         "番号は 5 桁なので、99999 を超えるシャードは作れず ValueError にする"]}

# 番号の桁数（設計書は 5 桁のゼロ埋め）
NUMBER_WIDTH = 5
# 既定の拡張子（設計書の例に合わせる）
DEFAULT_EXTENSION = "safetensors"


# {"責務":{"_check_layers":"層の列の形と値を検査し、名前の重複やバイト数の不正を拒否する"},
#  "処理":["列が空でないか確かめる","各要素が (名前, バイト数) の組か確かめる","名前が空でない文字列か、重複していないか確かめる","バイト数が 0 以上の整数か確かめる"],
#  "引数":{"layers":"(名前, バイト数) の組の列"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"列が空、組の形が違う、名前が空や重複、バイト数が整数でない・負の時"}}
def _check_layers(layers):
    if not isinstance(layers, (list, tuple)) or len(layers) == 0:
        raise ValueError("層の列は 1 つ以上の (名前, バイト数) の列で指定してください")
    seen = set()
    for item in layers:
        # 組の形（長さ 2）でなければ拒否する
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError("各層は (名前, バイト数) の組で指定してください")
        name, nbytes = item
        if not isinstance(name, str) or name == "":
            raise ValueError("層の名前は空でない文字列にしてください")
        if name in seen:
            raise ValueError(f"層の名前が重複しています: {name}")
        seen.add(name)
        # bool は int の一種なので、明示的に除外する
        if isinstance(nbytes, bool) or not isinstance(nbytes, int) or nbytes < 0:
            raise ValueError(f"バイト数は 0 以上の整数にしてください: {name}")


# {"責務":{"_check_max_bytes":"上限バイト数が None か正の整数であることを確かめる"},
#  "引数":{"max_bytes":"上限バイト数（None は分割しない）"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"0 以下や整数でない時"}}
def _check_max_bytes(max_bytes):
    if max_bytes is None:
        return
    if isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or max_bytes <= 0:
        raise ValueError("上限バイト数は正の整数か None にしてください")


# {"責務":{"_split_bytes":"1 層のバイト数を、上限を超えないように等しい部分へ割る"},
#  "処理":["上限が無い、または層が上限以下なら 1 部分のままにする","必要な部分数を切り上げで求める","基本の大きさを割り算で求め、余りは先頭の部分へ 1 ずつ足す"],
#  "引数":{"nbytes":"層のバイト数（0 以上）","max_bytes":"上限バイト数（None は分割しない）"},
#  "戻り値":{"sizes":"各部分のバイト数の列（合計は nbytes と一致する）"},
#  "補足":["0 バイトの層は 1 部分（0 バイト）にする"]}
def _split_bytes(nbytes, max_bytes):
    # 分割しない場合（上限なし、または上限以下）は 1 部分のまま
    if max_bytes is None or nbytes <= max_bytes:
        return [nbytes]
    # 上限を超えないために必要な部分数（切り上げ）
    parts = -(-nbytes // max_bytes)
    base, rem = divmod(nbytes, parts)
    # 余りは先頭から 1 バイトずつ足すので、どの部分も上限を超えない
    return [base + 1 if i < rem else base for i in range(parts)]


# {"責務":{"plan_shards":"層の名前とバイト数の列から、通り道の順の連番シャードの計画を返す"},
#  "処理":["入力を検査する","層を順番どおりに見て、上限で分けた部分ごとに連番を振る","番号を 5 桁のゼロ埋めにし、拡張子をつけたファイル名を作る"],
#  "引数":{"layers":"推論の通り道の順に並んだ (層の名前, バイト数) の列","max_bytes":"1 シャードの上限バイト数（None なら分割しない）","extension":"ファイルの拡張子（ドットなし）"},
#  "戻り値":{"plan":"シャードの配列。各要素は number（5 桁の文字列）、filename、layer（層の名前）、part（層の中の番号、1 始まり）、parts（その層の部分数）、bytes（バイト数）"},
#  "エラー":{"ValueError":"層の形や値が不正、上限が不正、拡張子が空、または番号が 99999 を超える時"}}
def plan_shards(layers, max_bytes=None, extension=DEFAULT_EXTENSION):
    _check_layers(layers)
    _check_max_bytes(max_bytes)
    if not isinstance(extension, str) or extension == "" or "." in extension or "/" in extension:
        raise ValueError("拡張子は空でなく、ドットとスラッシュを含まない文字列にしてください")

    plan = []
    number = 0
    for name, nbytes in layers:
        sizes = _split_bytes(nbytes, max_bytes)
        for index, size in enumerate(sizes, start=1):
            number += 1
            # 桁あふれは番号の形を壊すので、計画の段階で拒否する
            if number > 10 ** NUMBER_WIDTH - 1:
                raise ValueError("シャードの数が 99999 を超えています")
            text = str(number).zfill(NUMBER_WIDTH)
            plan.append({
                "number": text,
                "filename": f"{text}.{extension}",
                "layer": name,
                "part": index,
                "parts": len(sizes),
                "bytes": size,
            })
    return plan
