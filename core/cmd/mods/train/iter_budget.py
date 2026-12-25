"""低メモリの反復推論向けに、ピークメモリを見積もる純粋関数群です（I/Oは行いません）。

重みを共有するかどうかと、メモリに同時に保持するステップ数から、推定ピークバイト数を求めます。
"""

import math

# 活性化値1要素あたりのバイト数（float32 を想定）です。
_BYTES_PER_ACTIVATION = 4

# GB 表示に使う換算値（10 の 9 乗）です。
_GB = 1_000_000_000


# {"責務":"整数引数の型と下限を検査する","処理":["bool は整数として扱わないため先に除外する","int でなければ TypeError を送出する","下限未満なら ValueError を送出する"],"引数":{"name":"引数名（メッセージ用）","value":"検査対象の値","minimum":"許容する最小値"},"戻り値":"検査を通った値をそのまま返す","エラー":"型が不正なら TypeError、範囲外なら ValueError（日本語）"}
def _require_int(name, value, minimum):
    # bool は int の派生型なので、明示的に除外します。
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください。")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください。")
    return value


# {"責務":"bool 引数の型を検査する","処理":["bool でなければ TypeError を送出する"],"引数":{"name":"引数名（メッセージ用）","value":"検査対象の値"},"戻り値":"検査を通った値をそのまま返す","エラー":"bool でなければ TypeError（日本語）"}
def _require_bool(name, value):
    if not isinstance(value, bool):
        raise TypeError(f"{name} は bool で指定してください。")
    return value


# {"責務":"正の数（bytes_per_param 用）の型と値を検査する","処理":["bool を除外し、int か float であることを確かめる","有限で 0 より大きいことを確かめる"],"引数":{"name":"引数名（メッセージ用）","value":"検査対象の値"},"戻り値":"検査を通った値をそのまま返す","エラー":"型が不正なら TypeError、0 以下または非有限なら ValueError（日本語）"}
def _require_positive_number(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は数値で指定してください。")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} は 0 より大きい有限の数で指定してください。")
    return value


# {"責務":"上限・推定値として使う非負の整数を検査する","処理":["bool を除外し、int であることを確かめる","0 以上であることを確かめる"],"引数":{"name":"引数名（メッセージ用）","value":"検査対象の値"},"戻り値":"検査を通った値をそのまま返す","エラー":"int でない、または負の値なら ValueError（日本語）"}
def _require_non_negative_int(name, value):
    # fits や explain は、型が不正な場合も ValueError を返す仕様です。
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は 0 以上の int で指定してください。")
    if value < 0:
        raise ValueError(f"{name} は 0 以上で指定してください。")
    return value


# {"責務":"反復推論のピークメモリ（バイト数）を推定する","処理":["各引数の型と範囲を検査する","重みのバイト数を求める（共有なら1回分、非共有ならステップ数分）","ステップごとの活性化バイト数に保持ステップ数を掛ける","両者を足し、切り上げて int で返す"],"引数":{"params":"モデルのパラメータ数（1以上の int）","bytes_per_param":"パラメータ1つあたりのバイト数（0より大きい数）","batch":"バッチサイズ（1以上の int）","seq_len":"系列長（1以上の int）","hidden":"隠れ層の次元（1以上の int）","steps_in_memory":"同時にメモリへ保持する反復ステップ数（1以上の int）","shared_weights":"重みを反復間で共有するかどうか（bool）"},"戻り値":"推定ピークバイト数（int）","エラー":"型が不正なら TypeError、範囲外なら ValueError（日本語）"}
def estimate_peak_bytes(params, bytes_per_param, batch, seq_len, hidden, steps_in_memory, shared_weights):
    _require_int("params", params, 1)
    _require_positive_number("bytes_per_param", bytes_per_param)
    _require_int("batch", batch, 1)
    _require_int("seq_len", seq_len, 1)
    _require_int("hidden", hidden, 1)
    _require_int("steps_in_memory", steps_in_memory, 1)
    _require_bool("shared_weights", shared_weights)

    # 共有時は重みを1回分だけ、非共有時はステップごとに別の重みを保持します。
    weight_copies = 1 if shared_weights else steps_in_memory
    weight_bytes = params * bytes_per_param * weight_copies

    # 活性化はステップごとに保持するため、ステップ数を掛けます。
    activation_bytes_per_step = batch * seq_len * hidden * _BYTES_PER_ACTIVATION
    activation_bytes = activation_bytes_per_step * steps_in_memory

    # 小数の bytes_per_param でも見積もりが過小にならないよう切り上げます。
    return int(math.ceil(weight_bytes + activation_bytes))


# {"責務":"推定値が上限に収まるかを判定する","処理":["推定値と上限が非負の int であることを検査する","推定値が上限以下かを返す（等しい場合は収まる）"],"引数":{"estimate_bytes":"推定ピークバイト数（0以上の int）","limit_bytes":"メモリ上限のバイト数（0以上の int）"},"戻り値":"推定値が上限以下なら True、超えるなら False","エラー":"int でない、または負の値なら ValueError（日本語）"}
def fits(estimate_bytes, limit_bytes):
    _require_non_negative_int("estimate_bytes", estimate_bytes)
    _require_non_negative_int("limit_bytes", limit_bytes)
    return estimate_bytes <= limit_bytes


# {"責務":"上限に収まる最大の保持ステップ数を選ぶ","処理":["上限と max_steps の型・範囲を検査する","1 ステップでも収まらなければ ValueError を送出する","推定値はステップ数に対して単調増加なので、二分探索で最大の収まるステップ数を求める"],"引数":{"limit_bytes":"メモリ上限のバイト数（0以上の int）","params":"モデルのパラメータ数（1以上の int）","bytes_per_param":"パラメータ1つあたりのバイト数（0より大きい数）","batch":"バッチサイズ（1以上の int）","seq_len":"系列長（1以上の int）","hidden":"隠れ層の次元（1以上の int）","shared_weights":"重みを共有するかどうか（bool）","max_steps":"探索するステップ数の上限（1以上の int）"},"戻り値":"上限に収まる最大のステップ数（1以上の int）","エラー":"型が不正なら TypeError、範囲外または1ステップも収まらない場合は ValueError（日本語）"}
def choose_steps(limit_bytes, params, bytes_per_param, batch, seq_len, hidden, shared_weights, max_steps):
    _require_int("max_steps", max_steps, 1)
    _require_non_negative_int("limit_bytes", limit_bytes)

    def _estimate(steps):
        # 引数の検査は estimate_peak_bytes に任せます。
        return estimate_peak_bytes(params, bytes_per_param, batch, seq_len, hidden, steps, shared_weights)

    # 1 ステップでも収まらなければ、これ以上の探索は意味がありません。
    if not fits(_estimate(1), limit_bytes):
        raise ValueError("1 ステップでも上限に収まりません。上限を増やすか、パラメータ数や系列長を減らしてください。")

    # 収まる最小値 lo から、収まらない直前までを二分探索します。
    lo, hi = 1, max_steps
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if fits(_estimate(mid), limit_bytes):
            lo = mid
        else:
            hi = mid - 1
    return lo


# {"責務":"推定値と上限の判定結果を日本語の1行で説明する","処理":["推定値と上限を GB に換算し、小数第2位まで整形する","fits で収まるかを判定する","収まるかどうかを含む1行の文を返す"],"引数":{"estimate_bytes":"推定ピークバイト数（0以上の int）","limit_bytes":"メモリ上限のバイト数（0以上の int）"},"戻り値":"推定値（GB）と収まるかの判定を含む日本語の1行","エラー":"int でない、または負の値なら ValueError（日本語）"}
def explain(estimate_bytes, limit_bytes):
    _require_non_negative_int("estimate_bytes", estimate_bytes)
    _require_non_negative_int("limit_bytes", limit_bytes)

    estimate_gb = estimate_bytes / _GB
    limit_gb = limit_bytes / _GB
    if fits(estimate_bytes, limit_bytes):
        return f"推定ピークメモリは {estimate_gb:.2f} GB で、上限 {limit_gb:.2f} GB 以内に収まります。"
    return f"推定ピークメモリは {estimate_gb:.2f} GB で、上限 {limit_gb:.2f} GB を超えるため収まりません。"
