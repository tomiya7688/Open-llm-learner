"""シフト重み（DeepShift 風）の近似と演算を標準ライブラリだけで行うモジュール。

重みを sign * 2**exp の形に近似し、乗算を指数による拡大縮小（ldexp）に置き換える。
ビット並列の状態遷移（bit_state_step, run_states）も同じモジュールに置く。
"""

import math

# 符号として許す値（0 は零を表す）
_SIGN_VALUES = (-1, 0, 1)


# {"責務":"浮動小数点の重みを符号と2のべき指数で近似する","処理":["bool・NaN・無限大をValueErrorで拒否する","非数をTypeErrorで拒否する","0は零フラグ付きの表現を返す","指数をround(log2(abs(w)))で求める"],"引数":{"w":"近似する有限の数値"},"戻り値":"sign・exp・zeroを持つdict","エラー":"bool・NaN・無限大はValueError、非数はTypeError"}
def to_shift(w):
    # bool は int の一種だが重みとしては意味がないので先に拒否する
    if isinstance(w, bool):
        raise ValueError("bool は重みとして扱えません。数値を指定してください。")
    if not isinstance(w, (int, float)):
        raise TypeError("重みは数値（int または float）で指定してください。")
    value = float(w)
    if math.isnan(value) or math.isinf(value):
        raise ValueError("NaN と無限大は近似できません。有限の数値を指定してください。")
    if value == 0.0:
        return {"sign": 0, "exp": 0, "zero": True}
    sign = 1 if value > 0 else -1
    # 絶対値の2を底とする対数を四捨五入して指数にする
    exp = round(math.log2(abs(value)))
    return {"sign": sign, "exp": exp, "zero": False}


# {"責務":"シフト表現を検証する","処理":["dictであることを確かめる","キーが sign・exp・zero だけであることを確かめる","sign が -1・0・1 のいずれかであることを確かめる","exp が int で zero が bool であることを確かめる","零でないのに sign が 0 の組み合わせを拒否する"],"引数":{"s":"検証するシフト表現"},"戻り値":"なし（不正なら例外を送出する）","エラー":"形式や値が不正な時 ValueError"}
def _check_shift(s):
    # 形式の検証（dict・キー・型・値）をまとめて行う
    if not isinstance(s, dict):
        raise ValueError("シフト表現は dict で指定してください。")
    if set(s.keys()) != {"sign", "exp", "zero"}:
        raise ValueError("シフト表現のキーは sign・exp・zero の3つだけにしてください。")
    sign = s["sign"]
    exp = s["exp"]
    zero = s["zero"]
    # bool は True == 1 のため、値の比較の前に型で拒否する
    if isinstance(sign, bool) or sign not in _SIGN_VALUES:
        raise ValueError("sign は -1・0・1 のいずれかにしてください。")
    if isinstance(exp, bool) or not isinstance(exp, int):
        raise ValueError("exp は整数で指定してください。")
    if not isinstance(zero, bool):
        raise ValueError("zero は真偽値で指定してください。")
    if not zero and sign == 0:
        raise ValueError("零でないシフト表現の sign は 0 にできません。")


# {"責務":"シフト表現を実数の値に戻す","処理":["シフト表現を検証する","零なら0.0を返す","sign と 2**exp を ldexp で組み合わせる"],"引数":{"s":"to_shift が返したシフト表現"},"戻り値":"float の近似値","エラー":"形式や値が不正な時 ValueError"}
def from_shift(s):
    _check_shift(s)
    if s["zero"]:
        return 0.0
    return math.ldexp(float(s["sign"]), s["exp"])


# {"責務":"シフト重みの行列と入力ベクトルの積を、指数だけで計算する","処理":["xを数値の列として検証し float に変換する","各行の長さがxの長さと一致するか確かめる","各重みを検証し、零の重みは項を作らずに飛ばす","項を sign * x_j を 2**exp 倍（ldexp）した値として求めて行ごとに足す"],"引数":{"weights_shift":"行のリスト。各行はシフト表現のリスト","x":"入力ベクトル（数値のリスト）"},"戻り値":"各行の和からなる float のリスト","エラー":"行の長さ不一致や不正なシフト表現は ValueError、xの型不正は TypeError"}
def shift_matvec(weights_shift, x):
    if not isinstance(weights_shift, list):
        raise TypeError("weights_shift は行のリストで指定してください。")
    if not isinstance(x, list):
        raise TypeError("x は数値のリストで指定してください。")
    xs = []
    for v in x:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("x の要素は数値（int または float）で指定してください。")
        xs.append(float(v))
    result = []
    for row in weights_shift:
        if not isinstance(row, list):
            raise ValueError("weights_shift の各行はリストで指定してください。")
        if len(row) != len(xs):
            raise ValueError("行の長さが x の長さと一致しません。")
        total = 0.0
        for w, xj in zip(row, xs):
            _check_shift(w)
            # 零の重みは寄与がないので項を作らない
            if w["zero"]:
                continue
            # 乗算の代わりに、符号付きの入力を 2**exp 倍する
            total += math.ldexp(float(w["sign"]) * xj, w["exp"])
        result.append(total)
    return result


# {"責務":"整数の検証を行う（ビット列・個数の共通処理）","処理":["bool を拒否する","int でない値を拒否する","負の値を拒否する"],"引数":{"value":"検証する値","name":"エラー文に出す引数名"},"戻り値":"なし（不正なら例外を送出する）","エラー":"bool や負の値は ValueError、型違いは TypeError"}
def _check_non_negative_int(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name} に bool は指定できません。整数を指定してください。")
    if not isinstance(value, int):
        raise TypeError(f"{name} は整数で指定してください。")
    if value < 0:
        raise ValueError(f"{name} は 0 以上の整数にしてください。")


# {"責務":"1ステップのビット並列な状態遷移を行う","処理":["状態と入力を整数として検証する","両方の最大ビット長を求める","各ビット位置で（状態のビット, 入力のビット）を遷移表で引く","遷移先をそのビット位置へ移して OR で合成する"],"引数":{"state_bits":"現在の状態を表す非負整数","input_bits":"入力を表す非負整数","table":"(状態ビット, 入力ビット) をキーに次の状態を返す dict"},"戻り値":"次の状態を表す非負整数","エラー":"必要なキーが遷移表にない時 ValueError、型不正は TypeError"}
def bit_state_step(state_bits, input_bits, table):
    _check_non_negative_int(state_bits, "state_bits")
    _check_non_negative_int(input_bits, "input_bits")
    if not isinstance(table, dict):
        raise ValueError("table は dict で指定してください。")
    # 両方のビット長の大きい方までを処理対象にする
    width = max(state_bits.bit_length(), input_bits.bit_length())
    result = 0
    for b in range(width):
        s_b = (state_bits >> b) & 1
        i_b = (input_bits >> b) & 1
        key = (s_b, i_b)
        if key not in table:
            raise ValueError(f"遷移表に ({s_b}, {i_b}) の遷移がありません。")
        result |= table[key] << b
    return result


# {"責務":"入力列に沿って状態遷移を順に適用する","処理":["入力列がリストで空でないことを確かめる","初期状態から入力を1つずつ bit_state_step で適用する","最後の状態を返す"],"引数":{"initial_state":"初期状態の非負整数","input_bits_list":"入力ビット列（非負整数）のリスト","table":"bit_state_step と同じ遷移表"},"戻り値":"最後の状態を表す非負整数","エラー":"入力列が空なら ValueError、遷移表の不足は bit_state_step から ValueError"}
def run_states(initial_state, input_bits_list, table):
    if not isinstance(input_bits_list, list):
        raise TypeError("input_bits_list は整数のリストで指定してください。")
    if len(input_bits_list) == 0:
        raise ValueError("入力列が空です。1つ以上の入力を指定してください。")
    state = initial_state
    for input_bits in input_bits_list:
        state = bit_state_step(state, input_bits, table)
    return state


# {"責務":"シフト重みの行列積に必要な演算数を数える","処理":["行数と列数を非負整数として検証する","乗算は0回とする","加減算（シフト加算）は行数×列数回とする"],"引数":{"n_rows":"行数","n_cols":"列数"},"戻り値":"multiply と shift_add を持つdict","エラー":"負の値や bool は ValueError、型違いは TypeError"}
def count_ops(n_rows, n_cols):
    _check_non_negative_int(n_rows, "n_rows")
    _check_non_negative_int(n_cols, "n_cols")
    return {"multiply": 0, "shift_add": n_rows * n_cols}
