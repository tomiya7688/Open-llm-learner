# 能力ごとの学習の step 数（予算）を、重みの比で配分する純粋な関数の集まり（Issue #153）。標準ライブラリだけを使い、学習の状態やファイルには触れない。
# {"責務":{"モジュール":"学習の総 step 数を能力ごとに比例配分し、配分の割合の報告と、利得に応じた付け替えを行う"},
#  "処理":["重みと総数を検査する","最大剰余法で整数の配分を作り、合計を総数に一致させる","配分の割合を小数第4位に丸めて報告する","利得の低い側から高い側へ一歩ずつ移す"],
#  "引数":{},"戻り値":{},
#  "副作用":{"ファイル":"なし","通信":"なし","状態":"なし。引数を書き換えず、新しい list を返す"},
#  "エラー":"入力の型・範囲・組み合わせの誤りは ValueError（日本語のメッセージ）"}
import math
from fractions import Fraction


# {"責務":{"_is_int":"値が int（bool を除く）かを判定する"},
#  "処理":["bool を先に除外する","int なら True を返す"],
#  "引数":{"value":"判定する値"},
#  "戻り値":"int（bool を除く）なら True",
#  "副作用":"なし",
#  "エラー":"なし"}
def _is_int(value):
    # bool は int の派生なので、先に除外する
    if isinstance(value, bool):
        return False
    return isinstance(value, int)


# {"責務":{"_is_number":"値が有限の数（int か float、bool を除く）かを判定する"},
#  "処理":["bool を除外する","int または float で、NaN と無限大を除外する"],
#  "引数":{"value":"判定する値"},
#  "戻り値":"有限の数なら True",
#  "副作用":"なし",
#  "エラー":"なし"}
def _is_number(value):
    if isinstance(value, bool):
        return False
    if not isinstance(value, (int, float)):
        return False
    # NaN と無限大は重みや利得として意味を持たないので除外する
    return math.isfinite(value)


# {"責務":{"_check_weights":"重みの列を検査し、Fraction の列にして返す"},
#  "処理":["列（list か tuple）で、空でないかを確かめる","各要素が有限の数で、負でないかを確かめる","正の重みが一つ以上あるかを確かめる","各重みを Fraction にする（浮動小数の誤差を避ける）"],
#  "引数":{"weights":"重みの列"},
#  "戻り値":"Fraction の list",
#  "副作用":"なし",
#  "エラー":"型・範囲の誤り、または全部が 0 の時は ValueError"}
def _check_weights(weights):
    if not isinstance(weights, (list, tuple)):
        raise ValueError("重みは列（list）で指定してください")
    if len(weights) == 0:
        raise ValueError("重みが空です")
    result = []
    for w in weights:
        if not _is_number(w):
            raise ValueError("重みは有限の数で指定してください")
        if w < 0:
            raise ValueError("重みは負にできません")
        result.append(Fraction(w))
    # 全部が 0 だと比を作れないので、ここで止める
    if sum(result) == 0:
        raise ValueError("重みがすべて 0 のため配分できません")
    return result


# {"責務":{"allocate":"総 step 数を重みの比で整数に配分し、各部分が下限以上で、合計が総数と一致するようにする"},
#  "処理":["総数・下限・重みの型と範囲を検査する","総数が下限の合計より少ないなら止める","残り（総数 − 下限×個数）を重みの比で分ける","整数部分を取り、残りを小数部分の大きい順（同じなら番号の小さい順）に一つずつ配る","下限を足して返す"],
#  "引数":{"total":"配分する総 step 数（0 以上の int）","weights":"各部分の重みの列（非負の数、正のものが一つ以上）","floor":"各部分の下限（0 以上の int、既定 0）"},
#  "戻り値":"各部分の step 数の list。合計は total に一致する",
#  "副作用":"なし",
#  "エラー":"型・範囲の誤り、total < floor×個数、全部の重みが 0 の時は ValueError"}
def allocate(total, weights, floor=0):
    if not _is_int(total) or total < 0:
        raise ValueError("総数は 0 以上の整数で指定してください")
    if not _is_int(floor) or floor < 0:
        raise ValueError("下限は 0 以上の整数で指定してください")
    fracs = _check_weights(weights)
    n = len(fracs)
    if total < floor * n:
        raise ValueError("総数が下限の合計より少ないため配分できません")

    # 下限を先に全部に配り、残りだけを重みの比で分ける
    remaining = total - floor * n
    weight_sum = sum(fracs)
    exact = [remaining * w / weight_sum for w in fracs]
    base = [int(x) for x in exact]
    leftover = remaining - sum(base)

    # 小数部分の大きい順に、残りを一つずつ配る（同じ大きさなら番号の小さい順）
    order = sorted(range(n), key=lambda i: (-(exact[i] - base[i]), i))
    parts = [floor + b for b in base]
    for i in order[:leftover]:
        parts[i] += 1
    return parts


# {"責務":{"share_report":"各部分の割合を、合計に対する比として小数第4位に丸めて返す"},
#  "処理":["部分の列が空でなく、各要素が負でない int かを確かめる","合計が 0 でないかを確かめる","各部分を合計で割り、round(x, 4) にする"],
#  "引数":{"parts":"step 数の列（非負の int）"},
#  "戻り値":"各部分の割合の list（小数第4位）",
#  "副作用":"なし",
#  "エラー":"空、型の誤り、負の値、合計 0 の時は ValueError"}
def share_report(parts):
    if not isinstance(parts, (list, tuple)) or len(parts) == 0:
        raise ValueError("配分の結果は空でない列で指定してください")
    for p in parts:
        if not _is_int(p) or p < 0:
            raise ValueError("配分の結果は 0 以上の整数で指定してください")
    total = sum(parts)
    if total == 0:
        raise ValueError("配分の合計が 0 のため割合を出せません")
    return [round(p / total, 4) for p in parts]


# {"責務":{"reallocate":"利得の低い部分から高い部分へ、step を一歩ずつ移した新しい配分を返す"},
#  "処理":["配分・利得・移動数の型と範囲を検査する","移動数の回数だけ繰り返す","step が残っている部分のうち利得が最も低い部分（同じなら番号の小さい方）から一歩取る","取った部分以外で利得が最も高い部分（同じなら番号の小さい方）へ一歩渡す","合計が変わらないことを保って新しい list を返す"],
#  "引数":{"parts":"現在の step 数の列（非負の int）","gains":"各部分の利得の列（parts と同じ長さの有限の数）","total_shift":"移す step 数（0 以上の int、parts の合計以下）"},
#  "戻り値":"移し替え後の step 数の list。合計は sum(parts) に一致する",
#  "副作用":"なし。引数の parts は書き換えない",
#  "エラー":"型・範囲の誤り、長さの不一致、部分が 1 つしかないのに移す場合、移動数が合計を超える場合は ValueError"}
def reallocate(parts, gains, total_shift):
    if not isinstance(parts, (list, tuple)) or len(parts) == 0:
        raise ValueError("配分は空でない列で指定してください")
    for p in parts:
        if not _is_int(p) or p < 0:
            raise ValueError("配分の各要素は 0 以上の整数で指定してください")
    if not isinstance(gains, (list, tuple)) or len(gains) != len(parts):
        raise ValueError("利得は配分と同じ長さの列で指定してください")
    for g in gains:
        if not _is_number(g):
            raise ValueError("利得は有限の数で指定してください")
    if not _is_int(total_shift) or total_shift < 0:
        raise ValueError("移動数は 0 以上の整数で指定してください")
    if total_shift > sum(parts):
        raise ValueError("移動数が配分の合計を超えています")
    if total_shift > 0 and len(parts) < 2:
        raise ValueError("部分が 1 つだけでは移動できません")

    # 元の list は変えず、作業用の複写で一歩ずつ移す
    result = list(parts)
    for _ in range(total_shift):
        # 取る側：step が残っている中で利得が最も低い部分（同じなら番号の小さい方）
        donor = min(
            (i for i in range(len(result)) if result[i] > 0),
            key=lambda i: (gains[i], i),
        )
        # 渡す側：取る側以外で利得が最も高い部分（同じなら番号の小さい方）
        receiver = max(
            (i for i in range(len(result)) if i != donor),
            key=lambda i: (gains[i], -i),
        )
        result[donor] -= 1
        result[receiver] += 1
    return result
