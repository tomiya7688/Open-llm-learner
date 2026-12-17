# TAH の推論時間（1 トークンあたり、CPU）の計測値を要約し、関数の実行時間を測る純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 四分位は線形補間（位置 p × (n − 1) の前後の値を比例配分）で求める
# 判断: time_call は time.perf_counter で測り、返り値はミリ秒の列にする（関数名の ms の指定に合わせるため）
# 判断: 助走（warmup）の実行は計測に含めない
# 判断: 数値の列の NaN と無限大は不正として ValueError にする（bool は指定の通り ValueError、文字列などは TypeError）

import math
import time


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_quantile":"ソート済みの値の列から、線形補間で p 分位点を求める"},
#  "処理":["位置 p × (n − 1) を求める","前後の整数位置の値を、小数部の比で補間する"],
#  "引数":{"sorted_values":"昇順に並んだ 1 件以上の数値の列","p":"0 以上 1 以下の割合（0.25 など）"},
#  "戻り値":"補間した分位点（float）",
#  "副作用":"なし"}
def _quantile(sorted_values, p):
    n = len(sorted_values)
    pos = p * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(sorted_values[lo])
    frac = pos - lo
    return float(sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * frac)


# {"責務":{"summarize_latency":"計測値の列から件数・中央値・四分位・最小・最大を求める"},
#  "処理":["列が一覧か、1 件以上あるか確かめる","各要素が数値で、bool・NaN・無限大・負の値でないか確かめる","昇順に並べ、中央値・四分位・最小・最大を求める"],
#  "引数":{"samples_ms":"計測値（ミリ秒）の一覧（0 以上の数値、1 件以上）"},
#  "戻り値":{"n":"件数","median":"中央値","q1":"第 1 四分位","q3":"第 3 四分位","min":"最小","max":"最大"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"一覧でない時、要素が数値でない時（bool を除く）","ValueError":"空の時、bool・NaN・無限大・負の値の時"}}
def summarize_latency(samples_ms):
    if not isinstance(samples_ms, (list, tuple)):
        raise TypeError("samples_ms は数値の一覧（リストまたはタプル）で指定してください")
    if len(samples_ms) == 0:
        raise ValueError("samples_ms は 1 件以上指定してください")

    values = []
    for v in samples_ms:
        if isinstance(v, bool):
            raise ValueError("samples_ms に bool は使えません。数値で指定してください")
        if not isinstance(v, (int, float)):
            raise TypeError("samples_ms の要素は数値で指定してください")
        if math.isnan(v) or math.isinf(v):
            raise ValueError("samples_ms に NaN や無限大は使えません")
        if v < 0:
            raise ValueError("samples_ms は 0 以上の値で指定してください")
        values.append(v)

    ordered = sorted(values)
    return {
        "n": len(ordered),
        "median": _quantile(ordered, 0.5),
        "q1": _quantile(ordered, 0.25),
        "q3": _quantile(ordered, 0.75),
        "min": float(ordered[0]),
        "max": float(ordered[-1]),
    }


# {"責務":{"time_call":"関数を助走のあと繰り返し実行し、1 回ごとの時間（ミリ秒）の列を返す"},
#  "処理":["func が呼び出し可能か、repeat・warmup が整数か確かめる","repeat は 1 以上、warmup は 0 以上か確かめる","warmup 回は計測せずに実行する","repeat 回を perf_counter で挟んで計測し、ミリ秒に直す"],
#  "引数":{"func":"計測する関数（引数なしで呼び出せるもの）","repeat":"計測する回数（1 以上、既定 5）","warmup":"計測しない助走の回数（0 以上、既定 1）"},
#  "戻り値":"1 回ごとの時間（ミリ秒、float）の一覧。長さは repeat",
#  "副作用":"func を warmup + repeat 回実行する",
#  "エラー":{"TypeError":"func が呼び出し可能でない時、repeat・warmup が整数でない時","ValueError":"repeat が 1 未満、warmup が負の時"}}
def time_call(func, repeat=5, warmup=1):
    if not callable(func):
        raise TypeError("func は呼び出し可能なものを指定してください")
    if not _is_int(repeat):
        raise TypeError("repeat は整数で指定してください")
    if not _is_int(warmup):
        raise TypeError("warmup は整数で指定してください")
    if repeat < 1:
        raise ValueError("repeat は 1 以上で指定してください")
    if warmup < 0:
        raise ValueError("warmup は 0 以上で指定してください")

    # 助走は計測しない
    for _ in range(warmup):
        func()

    times = []
    for _ in range(repeat):
        start = time.perf_counter()
        func()
        times.append((time.perf_counter() - start) * 1000.0)
    return times
