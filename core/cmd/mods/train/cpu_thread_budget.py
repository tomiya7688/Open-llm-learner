# CPU のコア数と占有率から、使うスレッド数を決める（純粋関数。外部への通信・ファイル操作・画面への出力は行わない）。

# {"責務":{"thread_count":"CPU のコア数の占有率から、使うスレッド数を 1 以上・コア数以下に収めて返す"},
#  "処理":["total_cores と percent が正しい型と範囲かを確かめ、外れていれば ValueError を出す","total_cores * percent を 100 で割った商（床関数）を求める","結果を 1 以上 total_cores 以下に収めて返す"],
#  "引数":{"total_cores":"CPU のコア数（1 以上の int。bool は不可）","percent":"占有率（1 以上 100 以下の int。bool は不可）"},
#  "戻り値":{"int":"使うスレッド数（1 以上 total_cores 以下）"},
#  "副作用":"なし",
#  "エラー":"total_cores が int でない・bool・1 未満、または percent が int でない・bool・1 未満・100 超の場合は ValueError",
#  "補足":"端数は切り捨てる（例: 10 コアの 25% は 2.5 → 2）。切り捨ての結果が 0 になる場合は最低の 1 とする。浮動小数点は使わず整数演算で求める。"}
def thread_count(total_cores: int, percent: int) -> int:
    # bool は int の一種だが、コア数や占有率としては不正なので先に弾く
    if isinstance(total_cores, bool) or not isinstance(total_cores, int):
        raise ValueError("total_cores は int で指定してください")
    if total_cores < 1:
        raise ValueError("total_cores は 1 以上で指定してください")
    if isinstance(percent, bool) or not isinstance(percent, int):
        raise ValueError("percent は int で指定してください")
    if percent < 1 or percent > 100:
        raise ValueError("percent は 1 以上 100 以下で指定してください")

    # 整数の割り算（//）は床関数と同じ結果になり、浮動小数点の誤差も入らない
    raw = total_cores * percent // 100
    # 最低 1 スレッド、最大はコア数に収める
    return min(max(raw, 1), total_cores)
