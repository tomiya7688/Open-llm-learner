"""Issue #139 の選択的スキャンとデルタ則状態更新を、標準ライブラリだけで計算する純粋関数群。

学習ループや実際のモデルへの接続は行わない。試験と設計検証のための参照実装である。
"""

import math


# {"責務":"数値が有限な実数であることを検査して float に変換する","処理":["bool を拒否する","int と float 以外を拒否する","NaN と無限大を拒否する"],"引数":{"value":"検査対象の値","name":"エラーメッセージに出す引数名"},"戻り値":"検査済みの float","エラー":"ValueError: 数値でない、bool、または有限でない場合"}
def _finite_number(value, name):
    # bool は int の派生型なので、数値として扱う前に拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は有限な数値である必要があります: {value!r}")
    result = float(value)
    # NaN と無限大は計算結果を壊すため拒否する
    if not math.isfinite(result):
        raise ValueError(f"{name} は有限な数値である必要があります: {value!r}")
    return result


# {"責務":"引数がリストまたはタプルであることを検査し、リストに変換する","処理":["list と tuple 以外を拒否する","list に変換して返す"],"引数":{"value":"検査対象","name":"引数名"},"戻り値":"list","エラー":"ValueError: list でも tuple でもない場合"}
def _as_list(value, name):
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{name} はリストである必要があります")
    return list(value)


# {"責務":"減衰係数が閉区間 [0, 1] の有限な数値であることを検査する","処理":["有限な数値として検査する","0 以上 1 以下かを確かめる"],"引数":{"value":"検査対象の減衰係数","name":"引数名"},"戻り値":"検査済みの float","エラー":"ValueError: 数値でない、または [0, 1] の外の場合"}
def _unit_interval(value, name):
    result = _finite_number(value, name)
    if result < 0.0 or result > 1.0:
        raise ValueError(f"{name} は 0 以上 1 以下である必要があります: {value!r}")
    return result


# {"責務":"選択的スキャンの一次線形再帰 h_t = a_t * h_{t-1} + b_t * x_t を計算する","処理":["3 つの入力をリストに変換する","長さが一致するかを確かめる","各要素を有限な数値として検査する","減衰係数が [0, 1] にあるかを確かめる","h_{-1} = 0 から再帰で各 h_t を求める"],"引数":{"xs":"入力系列 x_t","decays":"減衰係数の系列 a_t（0 以上 1 以下）","inputs":"入力の重みの系列 b_t"},"戻り値":"h_t の list（長さは入力と同じ）","エラー":"ValueError: 長さ不一致、型不正、非有限値、減衰係数の範囲外"}
def selective_scan(xs, decays, inputs):
    xs_list = _as_list(xs, "xs")
    decay_list = _as_list(decays, "decays")
    input_list = _as_list(inputs, "inputs")
    # 三つの系列は同じ時刻を指すので、長さが揃っていなければ計算できない
    if not (len(xs_list) == len(decay_list) == len(input_list)):
        raise ValueError("xs, decays, inputs の長さが一致しません")
    xs_values = [_finite_number(x, "xs の要素") for x in xs_list]
    decay_values = [_unit_interval(a, "decays の要素") for a in decay_list]
    input_values = [_finite_number(b, "inputs の要素") for b in input_list]
    # 検査が済んでから再帰を回し、途中で失敗しないようにする
    h = 0.0
    states = []
    for x, a, b in zip(xs_values, decay_values, input_values):
        h = a * h + b * x
        states.append(h)
    return states


# {"責務":"ベクトル状態に対してデルタ則の更新を 1 ステップ行う","処理":["状態・鍵・目標値をリストに変換して長さを揃える","各要素が有限な数値であることを検査する","beta が [0, 1] にあるかを確かめる","要素ごとに S_i' = S_i + beta * (v_i - S_i * k_i) * k_i を計算する"],"引数":{"state":"現在の状態ベクトル S","key":"鍵ベクトル k（state と同じ長さ）","value":"目標値ベクトル v（state と同じ長さ）","beta":"更新の強さ（0 以上 1 以下）"},"戻り値":"更新後の状態ベクトル S' の list","エラー":"ValueError: 長さ不一致、型不正、非有限値、beta の範囲外"}
def delta_update(state, key, value, beta):
    state_list = _as_list(state, "state")
    key_list = _as_list(key, "key")
    value_list = _as_list(value, "value")
    # 鍵と目標値は状態と同じ次元でなければ要素ごとの更新が定まらない
    if not (len(state_list) == len(key_list) == len(value_list)):
        raise ValueError("state, key, value の長さが一致しません")
    state_values = [_finite_number(s, "state の要素") for s in state_list]
    key_values = [_finite_number(k, "key の要素") for k in key_list]
    value_values = [_finite_number(v, "value の要素") for v in value_list]
    beta_value = _unit_interval(beta, "beta")
    updated = []
    for s, k, v in zip(state_values, key_values, value_values):
        # 現在の読み出し S_i * k_i と目標値 v_i の差を、鍵の方向へ beta 倍だけ書き込む
        error = v - s * k
        updated.append(s + beta_value * error * k)
    return updated


# {"責務":"二つの数値列が許容誤差の範囲で等しいかを要素ごとに比べる","処理":["両方をリストに変換して長さを確かめる","tol が 0 以上の有限な数値かを確かめる","各要素の差の絶対値が tol 以下かを調べる"],"引数":{"a":"比較する一方の数値列","b":"比較するもう一方の数値列","tol":"許容する絶対誤差（既定値 1e-9）"},"戻り値":"すべての要素が許容誤差内なら True、そうでなければ False","エラー":"ValueError: 長さ不一致、型不正、非有限値、tol が負の場合"}
def scan_reference_equal(a, b, tol=1e-9):
    a_list = _as_list(a, "a")
    b_list = _as_list(b, "b")
    if len(a_list) != len(b_list):
        raise ValueError("a と b の長さが一致しません")
    tolerance = _finite_number(tol, "tol")
    if tolerance < 0.0:
        raise ValueError("tol は 0 以上である必要があります")
    a_values = [_finite_number(x, "a の要素") for x in a_list]
    b_values = [_finite_number(y, "b の要素") for y in b_list]
    # 一つでも許容誤差を超えたら、全体は等しくないと判定する
    for x, y in zip(a_values, b_values):
        if abs(x - y) > tolerance:
            return False
    return True
