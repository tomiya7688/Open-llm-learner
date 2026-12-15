# 損失の列から移動平均と直近の傾きを求め、傾向を判定する（U3204）。純粋な関数のみで、外部への通信やファイルの読み書きはしない。
import math

# 判定の結果の文字列
VERDICT_INSUFFICIENT = "データ不足"
VERDICT_FLAT = "止まった"
VERDICT_DOWN = "下がっている"
VERDICT_UP = "上がっている"

# 0 除算を避けるための小さな数
_EPS = 1e-12


# {"責務":{"_check_losses":"損失の列が list か tuple で、各要素が bool でない有限の数であることを確かめ、float の list にする"},
#  "処理":["列が list か tuple か確かめる","各要素が bool でない int か float か確かめる","float の NaN と無限大を拒否する","float の list にして返す"],
#  "引数":{"losses":"損失の列"},"戻り値":{"values":"float の list"},"副作用":{"対象":"なし"},
#  "エラー":{"ValueError":"列でない、要素が数でない（bool を含む）、NaN・無限大、または float に変換できない大きさ"}}
def _check_losses(losses):
    # 列は list か tuple でなければならない
    if not isinstance(losses, (list, tuple)):
        raise ValueError("losses は list か tuple である必要があります")
    values = []
    for value in losses:
        # bool は数として扱わない
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("losses の要素は数（int か float、bool 不可）である必要があります")
        try:
            number = float(value)
        except OverflowError:
            raise ValueError("losses の要素が大きすぎます")
        # NaN と無限大は判定できない
        if not math.isfinite(number):
            raise ValueError("losses の要素は NaN や無限大であってはなりません")
        values.append(number)
    return values


# {"責務":{"_check_window":"window が 1 以上の int（bool 不可）であることを確かめる"},
#  "処理":["int か確かめる（bool は除く）","1 以上か確かめる"],
#  "引数":{"window":"移動平均の幅"},"戻り値":[],"副作用":{"対象":"なし"},
#  "エラー":{"ValueError":"int でない（bool を含む）、または 1 未満"}}
def _check_window(window):
    # bool は整数として扱わない
    if isinstance(window, bool) or not isinstance(window, int):
        raise ValueError("window は int である必要があります")
    if window < 1:
        raise ValueError("window は 1 以上である必要があります")


# {"責務":{"_check_flat_ratio":"flat_ratio が 0 より大きい有限の数（bool 不可）であることを確かめる"},
#  "処理":["数か確かめる（bool は除く）","NaN と無限大でないか確かめる","0 より大きいか確かめる"],
#  "引数":{"flat_ratio":"止まったとみなす相対的な変化の上限"},"戻り値":[],"副作用":{"対象":"なし"},
#  "エラー":{"ValueError":"数でない（bool を含む）、NaN・無限大、または 0 以下"}}
def _check_flat_ratio(flat_ratio):
    # bool は数として扱わない
    if isinstance(flat_ratio, bool) or not isinstance(flat_ratio, (int, float)):
        raise ValueError("flat_ratio は数である必要があります")
    if not math.isfinite(float(flat_ratio)):
        raise ValueError("flat_ratio は有限の数である必要があります")
    if flat_ratio <= 0:
        raise ValueError("flat_ratio は 0 より大きい必要があります")


# {"責務":{"judge_loss_trend":"損失の列の直近 window 個の平均と、その前の window 個の平均を比べ、傾向の判定と傾きを返す（U3204）"},
#  "処理":["losses・window・flat_ratio を確かめる","列の長さが window * 2 未満なら「データ不足」と 0.0 を返す","直近 window 個の平均 recent_mean と、その前 window 個の平均 prev_mean を求める","傾き slope を (recent_mean - prev_mean) / window とする","相対変化が flat_ratio 以下なら「止まった」","recent_mean が prev_mean より小さければ「下がっている」、そうでなければ「上がっている」"],
#  "引数":{"losses":"損失の列（数の list か tuple）","window":"平均を取る個数（1 以上の int）","flat_ratio":"止まったとみなす相対的な変化の上限（0 より大きい有限の数）"},
#  "戻り値":{"result":"{\"verdict\": 判定の文字列, \"recent_mean\": 直近の平均（float）, \"slope\": 傾き（float）}"},
#  "副作用":{"対象":"なし"},
#  "エラー":{"ValueError":"入力の型・範囲が不正（losses の NaN・無限大と bool を含む）"},
#  "補足":["判定の相対変化は |recent_mean - prev_mean| / max(|prev_mean|, 1e-12)","データ不足の時は recent_mean と slope を 0.0 にする","判定の境界（flat_ratio ちょうど）は「止まった」に含める"]}
def judge_loss_trend(losses, window, flat_ratio):
    # 先に入力を確かめ、不正なら判定しない
    values = _check_losses(losses)
    _check_window(window)
    _check_flat_ratio(flat_ratio)

    # 直近と、その前の区間が両方そろわない時はデータ不足
    if len(values) < window * 2:
        return {"verdict": VERDICT_INSUFFICIENT, "recent_mean": 0.0, "slope": 0.0}

    # 末尾の window 個が直近、その前の window 個が比べる相手
    recent = values[-window:]
    prev = values[-2 * window:-window]
    recent_mean = sum(recent) / window
    prev_mean = sum(prev) / window
    slope = (recent_mean - prev_mean) / window

    # 相対変化が小さければ止まったとみなす
    relative = abs(recent_mean - prev_mean) / max(abs(prev_mean), _EPS)
    if relative <= flat_ratio:
        verdict = VERDICT_FLAT
    elif recent_mean < prev_mean:
        verdict = VERDICT_DOWN
    else:
        verdict = VERDICT_UP
    return {"verdict": verdict, "recent_mean": recent_mean, "slope": slope}
