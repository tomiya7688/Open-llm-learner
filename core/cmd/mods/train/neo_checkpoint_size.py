# Neo のチェックポイント 1 件の大きさ（バイト）を、パラメーター数から見積もる純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 大きさは int(params × weight_bytes × (1 + optimizer_factor)) とし、小数は切り捨てる
# 判断: optimizer_factor の既定値 2.0 は、判断として Adam 系の 2 倍分（平均と分散）を表す値とする
# 判断: optimizer_factor は int か float を受け、bool・NaN・無限大は弾く
# 判断: 戻り値は仕様どおり int の 1 つの値とする（辞書やリストにしない）

import math


# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["estimate_checkpoint_bytes の params と weight_bytes の確認に使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、数としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"estimate_checkpoint_bytes":"パラメーター数・重みの 1 要素の大きさ・オプティマイザの倍率から、チェックポイント 1 件の大きさを見積もる"},
#  "処理":["params と weight_bytes の型と値を確かめる","optimizer_factor が int か float で、有限かつ 0 以上か確かめる","params × weight_bytes × (1 + optimizer_factor) を求める","小数を切り捨てて int にして返す"],
#  "引数":{"params":"パラメーター数（0 以上の整数）","weight_bytes":"重み 1 要素の大きさ（バイト、1 以上の整数）","optimizer_factor":"オプティマイザ状態の倍率（0 以上、既定値 2.0）"},
#  "戻り値":{"bytes":"見積もったチェックポイントの大きさ（バイト、int）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"params か weight_bytes が int でない、optimizer_factor が int にも float にもならない時（bool を含む）","ValueError":"params が負、weight_bytes が 1 未満、optimizer_factor が負・NaN・無限大の時"},
#  "補足":["params が 0 なら 0 を返す","optimizer_factor が 0 なら、重みだけの大きさになる"]}
def estimate_checkpoint_bytes(params: int, weight_bytes: int = 2, optimizer_factor: float = 2.0) -> int:
    # パラメーター数と重みの大きさを確かめる
    _check_int("params", params, 0)
    _check_int("weight_bytes", weight_bytes, 1)

    # 倍率は int か float のみ。bool は数として扱わない
    if isinstance(optimizer_factor, bool) or not isinstance(optimizer_factor, (int, float)):
        raise TypeError("optimizer_factor は数値で指定してください")
    if not math.isfinite(optimizer_factor):
        raise ValueError("optimizer_factor は有限の数で指定してください")
    if optimizer_factor < 0:
        raise ValueError("optimizer_factor は 0 以上で指定してください")

    # 重みの分と、オプティマイザ状態の分を合わせた大きさを切り捨てて返す
    return int(params * weight_bytes * (1 + optimizer_factor))
