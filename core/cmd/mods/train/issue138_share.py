"""Issue #138 の重み共有・反復推論・適応計算の純粋関数を提供するモジュールです。

標準ライブラリだけを使い、学習ループやモデル構造には触れません。
入力の検査は各関数の先頭で行い、不正な値は日本語の ValueError で報告します。
"""


# {"責務":"整数の引数が int かつ下限以上であることを検査する（bool は整数として扱わない）","処理":["値が bool でないか検査する","値が int か検査する","値が下限以上か検査する"],"引数":{"name":"エラー文に使う引数名","value":"検査する値","minimum":"許容する下限"},"戻り値":"None（検査を通った場合）","エラー":"int でない・bool・下限未満の時は ValueError（日本語）"}
def _check_int(name, value, minimum):
    # bool は int の派生型だが、回数や個数としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + " は int である必要があります")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上である必要があります")


# {"責務":"層数を異なるブロックの繰り返しで実現したときのパラメータ数を求める","処理":["layers が 1 以上の int か検査する","unique_blocks が 1 以上の int か検査する","params_per_block が 1 以上の int か検査する","unique_blocks と params_per_block の積を返す（層数は共有の本数に影響しない）"],"引数":{"layers":"実現したい層数（int >= 1）","unique_blocks":"重みを持つ異なるブロックの数（int >= 1）","params_per_block":"1 ブロックあたりのパラメータ数（int >= 1、既定 1）"},"戻り値":"unique_blocks * params_per_block（int）","エラー":"型や範囲が不正な時は ValueError（日本語）"}
def shared_param_count(layers, unique_blocks, params_per_block=1):
    _check_int("layers", layers, 1)
    _check_int("unique_blocks", unique_blocks, 1)
    _check_int("params_per_block", params_per_block, 1)
    # 層ごとに別の重みを持たず、異なるブロックだけが重みを持つ
    return unique_blocks * params_per_block


# {"責務":"各層がどの共有ブロックを使うかの対応表を作る（循環再利用）","処理":["layers と unique_blocks が 1 以上の int か検査する","層 i に対して i を unique_blocks で割った余りを並べる"],"引数":{"layers":"実現したい層数（int >= 1）","unique_blocks":"異なるブロックの数（int >= 1）"},"戻り値":"長さ layers のブロック番号のリスト（0 始まり）","エラー":"型や範囲が不正な時は ValueError（日本語）"}
def unroll_schedule(layers, unique_blocks):
    _check_int("layers", layers, 1)
    _check_int("unique_blocks", unique_blocks, 1)
    # 0 から layers - 1 までの各層に、循環的にブロック番号を割り当てる
    return [i % unique_blocks for i in range(layers)]


# {"責務":"反復回数と 1 回あたりの演算量から総演算量を求める","処理":["steps と flops_per_step が 0 以上の int か検査する","両者の積を返す"],"引数":{"steps":"反復回数（int >= 0）","flops_per_step":"1 回の反復の演算量（int >= 0）"},"戻り値":"steps * flops_per_step（int）","エラー":"型や範囲が不正な時は ValueError（日本語）"}
def iter_flops(steps, flops_per_step):
    _check_int("steps", steps, 0)
    _check_int("flops_per_step", flops_per_step, 0)
    return steps * flops_per_step


# {"責務":"信頼度が閾値に達した最初の反復番号（1 始まり）を求める早期終了の判定","処理":["confidences が空でない list か tuple か検査する","各信頼度が [0, 1] の実数か検査する","threshold が [0, 1] の実数か検査する","閾値以上になる最初の位置 + 1 を返す","見つからなければ全反復数を返す"],"引数":{"confidences":"反復ごとの信頼度のリスト（各値は [0, 1]）","threshold":"早期終了の閾値（[0, 1]）"},"戻り値":"実行した反復数（int, 1 以上）","エラー":"空・型不正・範囲外の値の時は ValueError（日本語）"}
def early_exit_steps(confidences, threshold):
    if not isinstance(confidences, (list, tuple)) or len(confidences) == 0:
        raise ValueError("confidences は空でない list である必要があります")
    for index, value in enumerate(confidences):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("confidences[" + str(index) + "] は実数である必要があります")
        # NaN は比較が偽になるため、範囲の検査で同時に拒否される
        if not (0.0 <= value <= 1.0):
            raise ValueError("confidences[" + str(index) + "] は [0, 1] の範囲である必要があります")
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise ValueError("threshold は実数である必要があります")
    if not (0.0 <= threshold <= 1.0):
        raise ValueError("threshold は [0, 1] の範囲である必要があります")
    # 閾値に達した最初の位置を探し、1 始まりの反復数に直す
    for index, value in enumerate(confidences):
        if value >= threshold:
            return index + 1
    # 閾値に達しなければ、全ての反復を実行したことになる
    return len(confidences)


# {"責務":"重みを共有したときのメモリ削減率を求める","処理":["layers と unique_blocks が 1 以上の int か検査する","unique_blocks が layers を超えないか検査する","1 - unique_blocks / layers を小数点以下 4 桁に丸める","丸め後の値が [0, 1) に入るか検査する"],"引数":{"layers":"実現したい層数（int >= 1）","unique_blocks":"異なるブロックの数（int >= 1、layers 以下）"},"戻り値":"削減率（float, 小数点以下 4 桁、[0, 1)）","エラー":"型や範囲が不正な時、または丸め後が 1.0 になる時は ValueError（日本語）"}
def memory_saving_ratio(layers, unique_blocks):
    _check_int("layers", layers, 1)
    _check_int("unique_blocks", unique_blocks, 1)
    if unique_blocks > layers:
        raise ValueError("unique_blocks は layers 以下である必要があります")
    ratio = round(1 - unique_blocks / layers, 4)
    # 丸めで 1.0 になる極端な層数は、仕様の [0, 1) を満たせないため拒否する
    if ratio >= 1.0:
        raise ValueError("削減率が丸め後に 1.0 になるため表現できません")
    return ratio
