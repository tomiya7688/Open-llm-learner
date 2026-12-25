"""BitNet 風の三値（-1, 0, 1）重みの量子化と、量子化を考慮した学習（QAT）用の補助関数。

標準ライブラリのみを使う純粋関数群で、ファイル入出力や外部状態は持たない。
式と符号化の仕様は docs/design/issue-137-ternary-quant.md を参照する。
"""

import math

# 2 ビット符号から三値への対応（0 は 0、1 は 1、2 は -1）。
_CODE_TO_VALUE = {0: 0, 1: 1, 2: -1}
# 三値から 2 ビット符号への対応。pack_bits の逆変換に使う。
_VALUE_TO_CODE = {0: 0, 1: 1, -1: 2}
# 辞書形式の量子化結果が必ず持つキーの集合。
_Q_KEYS = frozenset({"values", "scale"})


# {"責務":"有限な実数（bool を除く）であることを検査し float に変換する","処理":["bool を拒否する","int と float 以外を拒否する","NaN と無限大を拒否する","float に変換できない巨大な整数を拒否する"],"引数":{"value":"検査する値","name":"エラー文に出す名前"},"戻り値":"検査済みの値を float にしたもの","エラー":"有効な数値でない場合に ValueError（日本語）"}
def _check_finite(value, name):
    # bool は int の部分型なので先に除外する。
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は有限な数値である必要があります: {value!r}")
    try:
        number = float(value)
    except OverflowError:
        raise ValueError(f"{name} が大きすぎて扱えません: {value!r}")
    if not math.isfinite(number):
        raise ValueError(f"{name} は NaN や無限大にできません: {value!r}")
    return number


# {"責務":"重みリストの形と各要素を検査し、float のリストにする","処理":["リストであることを確認する","空でないことを確認する","各要素を有限な数値として検査する"],"引数":{"weights":"平坦な重みのリスト"},"戻り値":"検査済みの float リスト","エラー":"リストでない場合は TypeError、空や不正な要素の場合は ValueError（日本語）"}
def _check_weights(weights):
    if not isinstance(weights, list):
        raise TypeError(f"weights はリストである必要があります: {type(weights).__name__}")
    if len(weights) == 0:
        raise ValueError("weights は空にできません")
    # 要素ごとに検査し、以後の計算で同じ型を使えるよう float にそろえる。
    return [_check_finite(w, "weights の要素") for w in weights]


# {"責務":"三値の値が -1, 0, 1 のいずれかの int であることを判定する","処理":["bool を除外する","int 型であることを確認する","-1, 0, 1 のいずれかであることを確認する"],"引数":{"value":"判定する値"},"戻り値":"三値として有効なら True、そうでなければ False","エラー":"例外は送出しない"}
def _is_ternary(value):
    # 1.0 や True は値としては 1 と等しいが、符号化の入力としては不正とする。
    if isinstance(value, bool) or not isinstance(value, int):
        return False
    return value in (-1, 0, 1)


# {"責務":"三値量子化の結果（辞書）の形と中身を検査し、値とスケールを取り出す","処理":["辞書であることを確認する","キーが values と scale のみであることを確認する","values が空でない三値のリストであることを確認する","scale が 0 以上の有限な数であることを確認する"],"引数":{"q":"quantize_ternary の戻り値と同じ形の辞書"},"戻り値":"（values のリスト, scale の float）の組","エラー":"辞書でない場合は TypeError、形や値が不正な場合は ValueError（日本語）"}
def _check_ternary_q(q):
    if not isinstance(q, dict):
        raise TypeError(f"q は辞書である必要があります: {type(q).__name__}")
    if set(q.keys()) != _Q_KEYS:
        raise ValueError("q のキーは values と scale のみである必要があります")
    values = q["values"]
    if not isinstance(values, list):
        raise ValueError("values はリストである必要があります")
    if len(values) == 0:
        raise ValueError("values は空にできません")
    for v in values:
        if not _is_ternary(v):
            raise ValueError(f"values は -1, 0, 1 のみ使えます: {v!r}")
    scale = _check_finite(q["scale"], "scale")
    if scale < 0.0:
        raise ValueError(f"scale は 0 以上である必要があります: {scale!r}")
    return values, scale


# {"責務":"重みを三値（-1, 0, 1）とスケールに量子化する","処理":["重みを検査する","スケールを絶対値の平均とする","スケールが 0 なら全要素を 0 にする","0.5 倍のスケールを閾値として各要素を -1, 0, 1 に割り当てる"],"引数":{"weights":"空でない平坦な有限数のリスト"},"戻り値":"values（-1, 0, 1 の int リスト）と scale（float）を持つ辞書","エラー":"リストでない場合は TypeError、空や不正な要素の場合は ValueError（日本語）"}
def quantize_ternary(weights):
    ws = _check_weights(weights)
    # スケールは絶対値の平均。fsum で丸め誤差を抑える。
    scale = math.fsum(abs(w) for w in ws) / len(ws)
    if scale == 0.0:
        # 全要素が 0 の場合は閾値が 0 になるため、全て 0 とする。
        return {"values": [0] * len(ws), "scale": 0.0}
    threshold = 0.5 * scale
    values = []
    for w in ws:
        if w > threshold:
            values.append(1)
        elif w < -threshold:
            values.append(-1)
        else:
            values.append(0)
    return {"values": values, "scale": scale}


# {"責務":"三値量子化の結果から近似した実数の重みを復元する","処理":["辞書の形と値を検査する","各三値に scale を掛けて float にする"],"引数":{"q":"quantize_ternary の戻り値と同じ形の辞書"},"戻り値":"values[i] * scale の float リスト","エラー":"辞書でない場合は TypeError、キーや値が不正な場合は ValueError（日本語）"}
def dequantize_ternary(q):
    values, scale = _check_ternary_q(q)
    return [v * scale for v in values]


# {"責務":"元の重みと三値からの復元値との平均二乗誤差を求める","処理":["元の重みを検査する","q を復元して長さを比べる","各要素の差の二乗の平均を求める"],"引数":{"weights":"元の平坦な有限数のリスト","q":"quantize_ternary の戻り値と同じ形の辞書"},"戻り値":"平均二乗誤差（float、0 以上）","エラー":"重みやqが不正な場合は TypeError または ValueError、長さが一致しない場合は ValueError（日本語）"}
def quantization_error(weights, q):
    ws = _check_weights(weights)
    restored = dequantize_ternary(q)
    if len(ws) != len(restored):
        raise ValueError(
            f"weights と q の長さが一致しません: {len(ws)} と {len(restored)}"
        )
    return math.fsum((w - r) ** 2 for w, r in zip(ws, restored)) / len(ws)


# {"責務":"量子化を考慮した学習で使う straight-through estimator の勾配を求める","処理":["重みと勾配を検査する","クリップ値を検査する","絶対値がクリップ値以下の要素だけ勾配を通し、それ以外は 0 にする"],"引数":{"weights":"元の平坦な有限数のリスト","grad_out":"後段から来る勾配のリスト（weights と同じ長さ）","clip":"正の有限数のクリップ値"},"戻り値":"各要素の勾配（float リスト）","エラー":"型が不正な場合は TypeError、値や長さが不正な場合は ValueError（日本語）"}
def ste_grad(weights, grad_out, clip):
    ws = _check_weights(weights)
    if not isinstance(grad_out, list):
        raise TypeError(f"grad_out はリストである必要があります: {type(grad_out).__name__}")
    gs = [_check_finite(g, "grad_out の要素") for g in grad_out]
    if len(ws) != len(gs):
        raise ValueError(f"weights と grad_out の長さが一致しません: {len(ws)} と {len(gs)}")
    c = _check_finite(clip, "clip")
    if c <= 0.0:
        raise ValueError(f"clip は正の数である必要があります: {clip!r}")
    # クリップ範囲の外側の重みには勾配を流さない。
    return [g if abs(w) <= c else 0.0 for w, g in zip(ws, gs)]


# {"責務":"三値のリストを 1 要素 2 ビットでバイト列に詰める","処理":["値が -1, 0, 1 のいずれかであることを確認する","0 は 0、1 は 1、-1 は 2 の符号にする","1 バイトに 4 要素を入れ、先頭の要素を下位ビットに置く"],"引数":{"values":"-1, 0, 1 の int のリスト"},"戻り値":"ceil(n/4) バイトのバイト列","エラー":"リストでない場合は TypeError、三値以外の値がある場合は ValueError（日本語）"}
def pack_bits(values):
    if not isinstance(values, list):
        raise TypeError(f"values はリストである必要があります: {type(values).__name__}")
    out = bytearray((len(values) + 3) // 4)
    for i, v in enumerate(values):
        if not _is_ternary(v):
            raise ValueError(f"values は -1, 0, 1 のみ使えます: {v!r}")
        # 1 バイト内の位置は i の下位 2 ビットで決まり、バイト番号は i を 4 で割った商になる。
        out[i >> 2] |= _VALUE_TO_CODE[v] << ((i & 3) * 2)
    return bytes(out)


# {"責務":"pack_bits で詰めた 2 ビット符号を三値のリストに戻す","処理":["データ型と長さ n を検査する","必要なバイト数が足りるか確認する","各要素の 2 ビット符号を取り出して三値に戻す"],"引数":{"data":"pack_bits の戻り値のバイト列","n":"取り出す要素数（0 以上の int）"},"戻り値":"-1, 0, 1 の int のリスト（長さ n）","エラー":"型が不正な場合は TypeError、n が不正・データが短い・符号 3 を含む場合は ValueError（日本語）"}
def unpack_bits(data, n):
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError(f"data はバイト列である必要があります: {type(data).__name__}")
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError(f"n は 0 以上の整数である必要があります: {n!r}")
    needed = (n + 3) // 4
    if len(data) < needed:
        raise ValueError(f"データが短すぎます: {needed} バイト必要ですが {len(data)} バイトです")
    result = []
    for i in range(n):
        code = (data[i >> 2] >> ((i & 3) * 2)) & 3
        if code not in _CODE_TO_VALUE:
            # 符号 3 は三値のどれにも対応しないため、壊れたデータとして扱う。
            raise ValueError(f"不正な 2 ビット符号です: {code}")
        result.append(_CODE_TO_VALUE[code])
    return result


# {"責務":"パラメータ数から fp16 と三値パック形式のメモリ量（バイト）を見積もる","処理":["パラメータ数が 0 以上の int か確認する","fp16 は 1 要素 2 バイトとして計算する","三値パックは 1 要素 2 ビットとして切り上げ計算する"],"引数":{"n_params":"パラメータ数（0 以上の int）"},"戻り値":"fp16 と ternary_packed のバイト数を持つ辞書","エラー":"int でない場合、bool の場合、負の場合は ValueError（日本語）"}
def memory_bytes(n_params):
    if isinstance(n_params, bool) or not isinstance(n_params, int) or n_params < 0:
        raise ValueError(f"n_params は 0 以上の整数である必要があります: {n_params!r}")
    return {
        "fp16": 2 * n_params,
        # ceil(2n / 8) を整数演算で求める。
        "ternary_packed": (2 * n_params + 7) // 8,
    }
