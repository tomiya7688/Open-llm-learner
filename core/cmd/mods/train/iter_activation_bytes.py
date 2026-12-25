"""活性化値の型（fp32・fp16 など）に応じた1要素のバイト数と、型を指定したメモリ見積もりを求める純粋関数です（I/Oは行いません）。

既定の見積もり（iter_budget.py）は活性化を 4 バイト（fp32）として扱います。
このモジュールは型を指定できる版を提供し、既定の値は fp32 のままにします。
"""

# 型名から1要素あたりのバイト数への対応表です。
_DTYPE_BYTES = {
    "fp32": 4,
    "fp16": 2,
    "bf16": 2,
    "int8": 1,
}

# 重みの型は fp32 のまま固定する仕様のため、1パラメータあたりのバイト数です。
_WEIGHT_BYTES_PER_PARAM = 4


# {"責務":"非負の整数引数（bool を除く）の型と下限を検査する","処理":["bool を除外し、int であることを確かめる","0 未満なら ValueError を送出する"],"引数":{"name":"引数名（メッセージ用）","value":"検査対象の値"},"戻り値":"検査を通った値をそのまま返す","エラー":"int でない、または負の値なら ValueError（日本語）"}
def _require_non_negative_int(name, value):
    # bool は int の派生型なので、明示的に除外します。
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は 0 以上の int で指定してください。")
    if value < 0:
        raise ValueError(f"{name} は 0 以上で指定してください。")
    return value


# {"責務":"型名から活性化1要素あたりのバイト数を求める","処理":["型名が文字列で対応表にあるかを確かめる","対応するバイト数を返す"],"引数":{"dtype":"型名（\"fp32\"・\"fp16\"・\"bf16\"・\"int8\" のいずれか）"},"戻り値":"1要素あたりのバイト数（int）","エラー":"対応しない型・文字列でない値は ValueError（日本語）"}
def activation_bytes(dtype):
    # 文字列以外は対応表にないものとして扱います。
    if not isinstance(dtype, str) or dtype not in _DTYPE_BYTES:
        raise ValueError("dtype は fp32・fp16・bf16・int8 のいずれかで指定してください。")
    return _DTYPE_BYTES[dtype]


# {"責務":"型を指定して、重みと活性化の推定バイト数を求める","処理":["パラメータ数と活性化要素数の型と範囲を検査する","型から活性化1要素のバイト数を求める","重みは fp32 のまま 4 バイト × パラメータ数で計算する","活性化は 1 要素のバイト数 × 要素数で計算する","重み・活性化・合計を dict にまとめて返す"],"引数":{"params_count":"パラメータ数（0以上の int）","activation_count":"活性化の要素数（0以上の int）","dtype":"活性化の型名（fp32・fp16・bf16・int8 のいずれか）"},"戻り値":"{\"weights\": 重みのバイト数, \"activations\": 活性化のバイト数, \"total\": 合計}（すべて int）","エラー":"パラメータ数・要素数の型や範囲が不正、または dtype が対応しない場合は ValueError（日本語）"}
def estimate_with_dtype(params_count, activation_count, dtype):
    _require_non_negative_int("params_count", params_count)
    _require_non_negative_int("activation_count", activation_count)
    per_element = activation_bytes(dtype)

    # 重みは型によらず fp32 として数えます。
    weights = _WEIGHT_BYTES_PER_PARAM * params_count
    # 活性化は指定した型の 1 要素あたりのバイト数で数えます。
    activations = per_element * activation_count
    return {"weights": weights, "activations": activations, "total": weights + activations}
