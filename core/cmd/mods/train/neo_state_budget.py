# Neo の層ごとの状態メモリ量（バイト）を計算する純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 層の種類は M/W/G/S/A の 5 種とし、それ以外は ValueError にする
# 判断: dim は式に使わないが、負の値は不正として ValueError にする（引数の綴りや順番の間違いを早く見つけるため）
# 判断: M と S の量は文脈長（context）に依存しないため、context は計算に使わない
# 判断: bytes_per_value は 1 以上とし、0 は ValueError にする
# 判断: 整数の引数は bool を含めず、int 以外は TypeError にする

from __future__ import annotations

ALLOWED_KINDS = "MWGSA"
# S の式に使う固定の値（仕様で決まっている）
SSM_FIXED_VALUES = 16


# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["state_bytes と total_state_bytes の両方から使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、数値の引数としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"state_bytes":"1 層の状態メモリ量（バイト）を、層の種類と寸法から求める"},
#  "処理":["kind が文字列で M/W/G/S/A のどれか確かめる","整数の引数の型と最小値を確かめる","kind に応じた式で量を計算する","計算結果を整数で返す"],
#  "引数":{"kind":"層の種類（M/W/G/S/A のどれか）","context":"文脈長（トークン数）","dim":"モデル次元（式には使わない）","heads":"ヘッド数","head_dim":"ヘッドあたりの次元","window":"W の窓の長さ（既定 16）","bytes_per_value":"1 値あたりのバイト数（既定 2）"},
#  "戻り値":"その層の状態メモリ量（バイト、整数）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"kind が文字列でない時、または整数の引数が int でない時","ValueError":"kind が未知の時、または整数の引数が最小値より小さい時"},
#  "補足":["M は heads*head_dim*head_dim*bytes_per_value","S は heads*head_dim*16*bytes_per_value（16 は固定）","W は 2*heads*head_dim*min(context, window)*bytes_per_value","G と A は 2*heads*head_dim*context*bytes_per_value"]}
def state_bytes(kind: str, context: int, dim: int, heads: int, head_dim: int, window: int = 16, bytes_per_value: int = 2) -> int:
    # 種類は文字列で、許可された 1 文字である必要がある
    if not isinstance(kind, str):
        raise TypeError("kind は文字列で指定してください")
    if kind not in ALLOWED_KINDS or len(kind) != 1:
        raise ValueError("未知の層の種類です: " + kind)

    # 寸法の引数を確かめる（dim は式に使わないが、負の値は不正）
    _check_int("context", context, 0)
    _check_int("dim", dim, 0)
    _check_int("heads", heads, 0)
    _check_int("head_dim", head_dim, 0)
    _check_int("window", window, 0)
    _check_int("bytes_per_value", bytes_per_value, 1)

    # 種類ごとに式を分ける
    if kind == "M":
        # 文脈長に依存しない固定量
        return heads * head_dim * head_dim * bytes_per_value
    if kind == "S":
        # 文脈長に依存しない固定量（16 は仕様の固定値）
        return heads * head_dim * SSM_FIXED_VALUES * bytes_per_value
    if kind == "W":
        # 窓の長さと文脈長の小さい方だけを保持する
        kept = min(context, window)
        return 2 * heads * head_dim * kept * bytes_per_value
    # G と A は文脈長の全体を保持する
    return 2 * heads * head_dim * context * bytes_per_value


# {"責務":{"total_state_bytes":"空白区切りの層構成の各層の状態メモリ量と、その合計を求める"},
#  "処理":["layers が文字列か確かめる","空白で語に分け、語の文字を 1 文字 1 層として並べる","層が 1 つも無ければ ValueError にする","層ごとに state_bytes で量を求める","各層の量の配列と合計を返す"],
#  "引数":{"layers":"空白区切りの層構成文字列（例: \"M W G\"）","context":"文脈長","dim":"モデル次元","heads":"ヘッド数","head_dim":"ヘッドあたりの次元","window":"W の窓の長さ（既定 16）","bytes_per_value":"1 値あたりのバイト数（既定 2）"},
#  "戻り値":{"per_layer":"層の順の状態メモリ量の配列（バイト）","total":"全層の合計（バイト）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"layers が文字列でない時","ValueError":"層が 1 つも無い時、未知の層の文字がある時、整数の引数が不正な時"},
#  "補足":["層構成の順番の正しさは check_composition で確かめる（ここでは見ない）"]}
def total_state_bytes(layers: str, context: int, dim: int, heads: int, head_dim: int, window: int = 16, bytes_per_value: int = 2) -> dict:
    if not isinstance(layers, str):
        raise TypeError("layers は文字列で指定してください")

    # 空白を除いた各文字が 1 層になる
    kinds = "".join(layers.split())
    if not kinds:
        raise ValueError("層が 1 つもありません")

    # 層ごとに量を求める（未知の文字は state_bytes が ValueError にする）
    per_layer = []
    for kind in kinds:
        per_layer.append(
            state_bytes(kind, context, dim, heads, head_dim, window, bytes_per_value)
        )

    return {"per_layer": per_layer, "total": sum(per_layer)}
