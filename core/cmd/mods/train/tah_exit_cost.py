# 早期終了の層の位置から計算量の比と省ける割合を求める純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 早期終了なし（exit_layer が None）の時は、計算量の比 1.0、省ける割合 0.0 とする（設計の指定どおり）
# 判断: 省ける割合は (総層数 − 終了層) ÷ 総層数 で求め、比は 1 から引かずに直接求める（端数の誤差を避けるため）

# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"exit_cost_ratio":"早期終了の層から、計算量の比と省ける割合を求める"},
#  "処理":["total_layers が 1 以上の整数か確かめる","exit_layer が None なら比 1.0・省く割合 0.0 を返す","exit_layer が整数で 1 以上 total_layers 以下か確かめる","比は exit_layer ÷ total_layers、省く割合は (total_layers − exit_layer) ÷ total_layers を求める"],
#  "引数":{"total_layers":"総層数（1 以上の整数）","exit_layer":"早期終了する層の番号（1 以上 total_layers 以下の整数）、早期終了なしは None"},
#  "戻り値":{"ratio":"計算量の比（0 より大きく 1 以下）","saved_fraction":"省ける割合（0 以上 1 未満）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"total_layers が整数でない時、exit_layer が整数でも None でもない時（bool を含む）","ValueError":"total_layers が 1 未満の時、exit_layer が範囲外の時"},
#  "補足":["exit_layer が total_layers と同じ時は比 1.0・省く割合 0.0 になる","exit_layer が 1 の時は省く割合が最大（(総層数 − 1) ÷ 総層数）になる"]}
def exit_cost_ratio(total_layers, exit_layer):
    if not _is_int(total_layers):
        raise TypeError("total_layers は整数で指定してください")
    if total_layers < 1:
        raise ValueError("total_layers は 1 以上で指定してください")

    # 早期終了なしの時は、全層を使うものとして扱う
    if exit_layer is None:
        return {"ratio": 1.0, "saved_fraction": 0.0}

    if not _is_int(exit_layer):
        raise TypeError("exit_layer は整数または None で指定してください")
    if exit_layer < 1 or exit_layer > total_layers:
        raise ValueError("exit_layer は 1 以上 total_layers 以下で指定してください")

    ratio = exit_layer / total_layers
    saved_fraction = (total_layers - exit_layer) / total_layers
    return {"ratio": ratio, "saved_fraction": saved_fraction}
