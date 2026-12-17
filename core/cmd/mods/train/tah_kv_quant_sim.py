# TAH の KV 量子化の誤差を見積る純粋な関数（一様量子化のシミュレーション）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 一様量子化は最大絶対値 m で範囲を [-m, m] と決め、2^bits 段階の代表値に丸める（段階の間隔は 2m ÷ (2^bits − 1)）
# 判断: 最大絶対値が 0 の時は全要素が 0 なので、誤差 0 で原値をそのまま返す（間隔が 0 になるのを避けるため）
# 判断: 丸めは四捨五入（0.5 は切り上げ）とし、Python の銀行丸めに依らず結果を決める

import math

_BITS = (4, 8, 16)


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_check_values":"数値の列が 1 件以上の有限の数だけか確かめ、float の列にして返す"},
#  "引数":{"values":"確かめる数値の列"},
#  "戻り値":"float にした値の一覧",
#  "副作用":"なし",
#  "エラー":{"TypeError":"列でない時、または要素が数値でない時（bool を含む）","ValueError":"空の時、または NaN や無限大を含む時"}}
def _check_values(values):
    if not isinstance(values, (list, tuple)):
        raise TypeError("values は数値の列（リストまたはタプル）で指定してください")
    if len(values) == 0:
        raise ValueError("values が空です。1 件以上の数値を指定してください")

    xs = []
    for v in values:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("values の要素は数値で指定してください")
        x = float(v)
        if not math.isfinite(x):
            raise ValueError("values に NaN や無限大は指定できません")
        xs.append(x)
    return xs


# {"責務":{"_check_bits":"ビット数が 4・8・16 のいずれかか確かめる"},
#  "引数":{"bits":"確かめるビット数"},
#  "戻り値":"なし（不正なら例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"整数でない時（bool を含む）","ValueError":"4・8・16 以外の時"}}
def _check_bits(bits):
    if not _is_int(bits):
        raise TypeError("bits は整数で指定してください")
    if bits not in _BITS:
        raise ValueError("bits は 4・8・16 のいずれかで指定してください")


# {"責務":{"_quantize_value":"一つの値を、範囲 [-m, m] の 2^bits 段階の代表値に丸めて戻す"},
#  "引数":{"x":"丸める値","m":"最大絶対値（0 より大きい）","bits":"ビット数（4・8・16 のいずれか）"},
#  "戻り値":"代表値に戻した float",
#  "副作用":"なし",
#  "エラー":"なし（呼び出し側で検査済みの値を前提とする）"}
def _quantize_value(x, m, bits):
    levels = (1 << bits) - 1
    step = 2.0 * m / levels
    # 範囲の端からの位置を段階の番号にし、0 から levels の範囲に収める
    q = int(math.floor((x + m) / step + 0.5))
    if q < 0:
        q = 0
    if q > levels:
        q = levels
    return q * step - m


# {"責務":{"quantize_dequantize":"数値の列を一様量子化して戻し、誤差の最大と平均を返す"},
#  "処理":["values が 1 件以上の有限の数の列か確かめる","bits が 4・8・16 のいずれかか確かめる","16 bit は丸めず原値のまま誤差 0 として返す","最大絶対値が 0 なら全要素 0 として誤差 0 を返す","最大絶対値で範囲を決め、各値を 2^bits 段階に丸めて戻す","原値との絶対誤差の最大と平均を求める"],
#  "引数":{"values":"数値の列（1 件以上）","bits":"ビット数（4・8・16 のみ）"},
#  "戻り値":{"restored":"量子化して戻した値の列（float）","max_abs_error":"絶対誤差の最大","mean_abs_error":"絶対誤差の平均"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"values が列でない時、要素が数値でない時、bits が整数でない時","ValueError":"values が空・NaN・無限大を含む時、bits が 4・8・16 以外の時"},
#  "補足":["段階の間隔は 2 × 最大絶対値 ÷ (2^bits − 1)","誤差は各要素の |復元値 − 原値| の最大と平均で、どちらも 0 以上"]}
def quantize_dequantize(values, bits):
    xs = _check_values(values)
    _check_bits(bits)

    # 16 bit は丸めなしとし、誤差は 0 にする
    if bits == 16:
        return {"restored": list(xs), "max_abs_error": 0.0, "mean_abs_error": 0.0}

    m = max(abs(x) for x in xs)
    # 全要素が 0 の時は間隔が作れないので、そのまま返す
    if m == 0.0:
        return {"restored": [0.0 for _ in xs], "max_abs_error": 0.0, "mean_abs_error": 0.0}

    restored = [_quantize_value(x, m, bits) for x in xs]
    errors = [abs(r - x) for r, x in zip(restored, xs)]
    return {
        "restored": restored,
        "max_abs_error": max(errors),
        "mean_abs_error": sum(errors) / len(errors),
    }
