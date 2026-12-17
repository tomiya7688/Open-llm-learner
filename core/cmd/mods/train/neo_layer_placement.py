# Neo の各層を VRAM・RAM・ストレージのどれに置くかを、使う順に従って決める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 戻り値の各配列には、層の添字（layer_bytes の番号）を置く。量ではない
# 判断: 各配列の並びは use_order の順とする
# 判断: 層は use_order の順に 1 つずつ見て、VRAM に入れば VRAM、入らなければ RAM、入らなければストレージに置く
# 判断: 置いた層の量は、その場の残り容量から引く（後の層の判断に使う）
# 判断: ストレージは容量の上限が無いとみなし、必ず置ける
# 判断: 量が 0 の層は、VRAM の残りに関係なく VRAM に置く

from __future__ import annotations


# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["place_layers の量と容量の確認に使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、量や容量としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"place_layers":"層を使う順に VRAM・RAM・ストレージへ振り分け、置き先ごとの層の添字を返す"},
#  "処理":["layer_bytes と use_order が配列か確かめ、中身の型と負の量を確かめる","vram_bytes と ram_bytes の型と負の値を確かめる","use_order が layer_bytes の添字の並べ替えか確かめる","残りの VRAM と RAM の容量を用意する","use_order の順に、VRAM・RAM・ストレージの順で入る所を選ぶ","選んだ所の残り容量を量の分だけ減らし、添字を記録する"],
#  "引数":{"layer_bytes":"層ごとの量（バイト）の配列","vram_bytes":"VRAM の容量（バイト）","ram_bytes":"RAM の容量（バイト）","use_order":"層の添字を使う順に並べた配列"},
#  "戻り値":{"vram":"VRAM に置いた層の添字の配列（use_order の順）","ram":"RAM に置いた層の添字の配列（use_order の順）","storage":"ストレージに置いた層の添字の配列（use_order の順）"},
#  "副作用":"なし（引数の配列は変えない）",
#  "エラー":{"TypeError":"配列でない時、または中身や容量が int でない時","ValueError":"量や容量が負の時、use_order が添字の並べ替えでない時"},
#  "補足":["層が 0 個なら、3 つの配列はすべて空になる","同じ層は 1 度だけ置く"]}
def place_layers(layer_bytes: list, vram_bytes: int, ram_bytes: int, use_order: list) -> dict:
    # 層の量の配列を確かめる
    if not isinstance(layer_bytes, list):
        raise TypeError("layer_bytes は配列で指定してください")
    for index, size in enumerate(layer_bytes):
        _check_int("layer_bytes[" + str(index) + "]", size, 0)

    # 容量を確かめる
    _check_int("vram_bytes", vram_bytes, 0)
    _check_int("ram_bytes", ram_bytes, 0)

    # 使う順を確かめる（中身は整数で、0 から層数-1 までを 1 度ずつ含む必要がある）
    if not isinstance(use_order, list):
        raise TypeError("use_order は配列で指定してください")
    for position, index in enumerate(use_order):
        _check_int("use_order[" + str(position) + "]", index, 0)
    if sorted(use_order) != list(range(len(layer_bytes))):
        raise ValueError("use_order は layer_bytes の添字の並べ替えである必要があります")

    # 残りの容量。置くたびに減らす
    vram_left = vram_bytes
    ram_left = ram_bytes
    result = {"vram": [], "ram": [], "storage": []}

    # 使う順に 1 層ずつ、入る所を選ぶ
    for index in use_order:
        size = layer_bytes[index]
        if size <= vram_left:
            result["vram"].append(index)
            vram_left -= size
        elif size <= ram_left:
            result["ram"].append(index)
            ram_left -= size
        else:
            # ストレージは上限が無いので、ここには必ず置ける
            result["storage"].append(index)

    return result
