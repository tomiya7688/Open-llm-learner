# 縮尺（1:n）と図上の長さ・実長の換算、印画紙の寸法に写真が収まるかの確認（U2320）。標準ライブラリだけを使い、計算は Decimal で行う。
# {"責務":{"scale_tools":"縮尺の分母 n による図上の長さと実長の換算、印画紙の寸法への収まりの判定を提供する"},
#  "処理":["入力を検査する（正の有限の数・n は 1 以上・bool と数でない値を拒否）","換算は Decimal で行い、指定の桁で ROUND_HALF_UP に丸める","印画紙は引数の辞書の寸法を使い、回転を含めて収まりを判定する"],
#  "引数":{},"戻り値":"関数 map_to_real・real_to_map・paper_fit の結果（辞書）","副作用":{"ファイル":"なし","外部通信":"なし"}}
import math
from decimal import Decimal, ROUND_HALF_UP

# 実長の小数の桁（m）と図上の長さの小数の桁（mm）
REAL_QUANT = Decimal("0.001")  # 実長は小数第3位まで（m）
MAP_QUANT = Decimal("0.1")  # 図上の長さは小数第1位まで（mm）
MM_PER_M = Decimal("1000")  # 1 m は 1000 mm


# {"責務":{"_to_decimal":"数値を検査し、Decimal にして返す"},
#  "処理":["bool を除外する（数として扱わない）","int・float・Decimal であるかを確かめる","有限であるかを確かめる","float は文字列経由で Decimal にする（二進の誤差を避ける）"],
#  "引数":{"value":"検査して変換する値（int・float・Decimal）","name":"エラーに出す項目名"},
#  "戻り値":"Decimal の値",
#  "エラー":"bool・数でない・NaN・無限大は ValueError"}
def _to_decimal(value, name):
    # bool は int の一種なので、数として扱わないよう除外する
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError(f"{name} は数だけです")
    # 前の換算結果（Decimal）もそのまま渡せるようにする
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError(f"{name} は有限の数だけです")
        return value
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数だけです")
    return Decimal(str(value))


# {"責務":{"_check_positive":"正の有限の数を検査し、Decimal にして返す"},
#  "処理":["_to_decimal で数として確かめる","0 以下を拒否する"],
#  "引数":{"value":"検査する値","name":"エラーに出す項目名"},
#  "戻り値":"正の Decimal の値",
#  "エラー":"数でない・非有限・0 以下は ValueError"}
def _check_positive(value, name):
    dec = _to_decimal(value, name)
    if dec <= 0:
        raise ValueError(f"{name} は正の数だけです")
    return dec


# {"責務":{"_check_ratio":"縮尺の分母 n を検査し、Decimal にして返す"},
#  "処理":["正の有限の数であるかを確かめる","1 未満（1:n の n が 1 より小さい縮尺）を拒否する"],
#  "引数":{"ratio_n":"縮尺の分母 n（1:n の n）"},
#  "戻り値":"1 以上の Decimal の値",
#  "エラー":"数でない・非有限・0 以下・1 未満は ValueError"}
def _check_ratio(ratio_n):
    n = _check_positive(ratio_n, "縮尺の分母 n")
    # 1:n は n が 1 以上の縮尺だけを扱う（1:0.5 のような拡大図は対象外）
    if n < 1:
        raise ValueError("縮尺の分母 n は 1 以上にしてください")
    return n


# {"責務":{"map_to_real":"図上の長さ（mm）と縮尺の分母 n から実長（m）を求める"},
#  "処理":["図上の長さと n を検査する","実長（mm）= 図上の長さ × n を求める","m に直し、小数第3位を ROUND_HALF_UP で丸める","表示文を作る"],
#  "引数":{"map_length_mm":"図上の長さ（mm、正の数）","ratio_n":"縮尺の分母 n（1:n の n、1 以上）"},
#  "戻り値":"{\"meters\": 実長（m、Decimal、小数第3位）, \"display\": 日本語の1行の表示文}",
#  "エラー":"負・ゼロ・数でない・非有限・n が 1 未満の入力は ValueError",
#  "副作用":{"ファイル":"なし"}}
def map_to_real(map_length_mm, ratio_n):
    length = _check_positive(map_length_mm, "図上の長さ")
    n = _check_ratio(ratio_n)
    # 実長（m）= 図上の長さ（mm）× n ÷ 1000
    meters = (length * n / MM_PER_M).quantize(REAL_QUANT, rounding=ROUND_HALF_UP)
    display = f"図上 {length.normalize():f} mm は 1:{n.normalize():f} で実長 {meters} m です"
    return {"meters": meters, "display": display}


# {"責務":{"real_to_map":"実長（m）と縮尺の分母 n から図上の長さ（mm）を求める"},
#  "処理":["実長と n を検査する","図上の長さ（mm）= 実長（m）× 1000 ÷ n を求める","小数第1位を ROUND_HALF_UP で丸める"],
#  "引数":{"real_m":"実長（m、正の数）","ratio_n":"縮尺の分母 n（1:n の n、1 以上）"},
#  "戻り値":"図上の長さ（mm、Decimal、小数第1位）",
#  "エラー":"負・ゼロ・数でない・非有限・n が 1 未満の入力は ValueError",
#  "副作用":{"ファイル":"なし"}}
def real_to_map(real_m, ratio_n):
    real = _check_positive(real_m, "実長")
    n = _check_ratio(ratio_n)
    # 図上の長さ（mm）= 実長（m）× 1000 ÷ n
    return (real * MM_PER_M / n).quantize(MAP_QUANT, rounding=ROUND_HALF_UP)


# {"責務":{"_paper_size":"印画紙の辞書から縦横の寸法（mm）と名前を取り出して検査する"},
#  "処理":["辞書であるかを確かめる","width と height の正の有限の数を確かめる","name があれば文字列として確かめ、無ければ寸法の文字を名前にする"],
#  "引数":{"paper_mm":"印画紙の辞書（{\"width\": 幅 mm, \"height\": 高さ mm, \"name\": 名前（任意）}）"},
#  "戻り値":"(幅 Decimal, 高さ Decimal, 名前の文字列) の組",
#  "エラー":"辞書でない・キー不足・寸法不正・名前が文字列でない場合は ValueError"}
def _paper_size(paper_mm):
    if not isinstance(paper_mm, dict):
        raise ValueError("印画紙は寸法の辞書で渡してください")
    if "width" not in paper_mm or "height" not in paper_mm:
        raise ValueError("印画紙の辞書には width と height が必要です")
    paper_w = _check_positive(paper_mm["width"], "印画紙の幅")
    paper_h = _check_positive(paper_mm["height"], "印画紙の高さ")
    name = paper_mm.get("name")
    if name is None:
        # 名前が無い時は寸法の文字で示す
        name = f"{paper_w.normalize():f}×{paper_h.normalize():f} mm"
    if not isinstance(name, str) or name == "":
        raise ValueError("印画紙の名前は空でない文字列だけです")
    return paper_w, paper_h, name


# {"責務":{"paper_fit":"写真の寸法が印画紙に収まるか（縦横の回転を含む）を判定する"},
#  "処理":["写真の寸法と印画紙の寸法を検査する","写真がそのまま収まるか（幅・高さ）を確かめる","回転して収まるか（幅と高さを入れ替えて）を確かめる","収まるかの真偽と表示文を返す"],
#  "引数":{"width_mm":"写真の幅（mm、正の数）","height_mm":"写真の高さ（mm、正の数）","paper_mm":"印画紙の辞書（{\"width\": 幅 mm, \"height\": 高さ mm, \"name\": 名前（任意）}）。表は持たず、呼び出し側が渡す"},
#  "戻り値":"{\"fits\": 収まるかの bool, \"paper\": 印画紙の名前, \"display\": 日本語の1行の表示文}",
#  "エラー":"写真・印画紙の寸法の不正（負・ゼロ・数でない・非有限・辞書の不備）は ValueError",
#  "副作用":{"ファイル":"なし"}}
def paper_fit(width_mm, height_mm, paper_mm):
    photo_w = _check_positive(width_mm, "写真の幅")
    photo_h = _check_positive(height_mm, "写真の高さ")
    paper_w, paper_h, name = _paper_size(paper_mm)
    # そのまま置く向きと、90 度回転した向きのどちらかに収まればよい
    straight = photo_w <= paper_w and photo_h <= paper_h
    rotated = photo_h <= paper_w and photo_w <= paper_h
    fits = straight or rotated
    photo_text = f"{photo_w.normalize():f}×{photo_h.normalize():f} mm"
    if fits:
        turn = "回転して" if rotated and not straight else "そのまま"
        display = f"{photo_text} の写真は {name} に{turn}収まります"
    else:
        display = f"{photo_text} の写真は {name} に収まりません"
    return {"fits": fits, "paper": name, "display": display}
