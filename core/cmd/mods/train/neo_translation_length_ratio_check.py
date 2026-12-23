# 翻訳文の文字数が原文の文字数に対して妥当な比率の範囲に収まるかを確かめる関数を提供する。
# 比率が下限より小さい時は訳文の省略、上限より大きい時は水増しの疑いとして問題を記録する。
# {"責務":{"neo":"原文と訳文の文字数の比（訳文÷原文）を求め、下限と上限の範囲にあるかを検査する"},
#  "処理":["比率の範囲（下限・上限）が有限の実数で 0 < 下限 <= 上限 であることを確かめる","原文が空なら比率を求めず、問題「原文が空です」を記録する","原文が空でなければ比率を len(訳文)/len(原文) で求め、範囲外なら問題を記録する"],
#  "引数":{"source":"原文の文字列","target":"訳文の文字列","min_ratio":"許容する比率の下限（int または float）","max_ratio":"許容する比率の上限（int または float）"},
#  "戻り値":{"型":"なし","内容":"関数 neo_translation_length_ratio_check を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"比率の範囲が不正な時（有限でない・bool・下限が0以下・下限が上限より大きい）","TypeError":"source か target が str でない時"}}
import math


# {"責務":"比率の範囲（下限・上限）が有効かを確かめ、無効なら ValueError にする","処理":["bool は数値として扱わず ValueError にする","int または float でなければ ValueError にする","有限（inf と nan でない）かを確かめる","0 < 下限 <= 上限 かを確かめる"],"引数":{"min_ratio":"下限","max_ratio":"上限"},"戻り値":{"型":"なし","内容":"何も返さない（問題があれば例外）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"範囲が不正な時"}}
def _validate_ratio_bounds(min_ratio: float, max_ratio: float) -> None:
    # 下限と上限を順に確かめる（bool は int の部分型なので先に除外する）
    for name, value in (("min_ratio", min_ratio), ("max_ratio", max_ratio)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("%s は有限の数にしてください" % name)
        if not math.isfinite(value):
            raise ValueError("%s は有限の数にしてください" % name)
    # 下限は 0 より大きく、上限以下でなければならない
    if not (0 < min_ratio <= max_ratio):
        raise ValueError("0 < min_ratio <= max_ratio を満たしてください")


# {"責務":"訳文と原文の文字数の比を検査し、ok・比率・問題の一覧を dict で返す","処理":["比率の範囲を _validate_ratio_bounds で確かめる","source と target が str でなければ TypeError にする","原文が空なら ratio を None、ok を False にし、問題「原文が空です」を記録する","原文が空でなければ比率を求め、下限未満なら省略、上限超過なら水増しの問題を記録する","問題が無ければ ok を True にする"],"引数":{"source":"原文","target":"訳文","min_ratio":"許容する比率の下限","max_ratio":"許容する比率の上限"},"戻り値":{"型":"dict","内容":"ok（bool）・ratio（float または None）・problems（str の list）を持つ dict"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"比率の範囲が不正な時","TypeError":"source か target が str でない時"}}
def neo_translation_length_ratio_check(source: str, target: str, min_ratio: float, max_ratio: float) -> dict:
    # 比率の範囲が不正なら、判定に入る前に止める
    _validate_ratio_bounds(min_ratio, max_ratio)
    if not isinstance(source, str) or not isinstance(target, str):
        raise TypeError("source と target は str にしてください")

    problems = []
    # 原文が空だと比率を求められないので、比率を None にして不合格にする
    if len(source) == 0:
        problems.append("原文が空です")
        return {"ok": False, "ratio": None, "problems": problems}

    # 文字数の比（訳文÷原文）を求める
    ratio = len(target) / len(source)
    # 下限未満は訳文の省略、上限超過は水増しの疑いとして記録する（境界の値は許容）
    if ratio < min_ratio:
        problems.append("比率 %.3f が下限 %s 未満です（訳文の省略の疑い）" % (ratio, min_ratio))
    if ratio > max_ratio:
        problems.append("比率 %.3f が上限 %s を超えています（水増しの疑い）" % (ratio, max_ratio))

    return {"ok": len(problems) == 0, "ratio": ratio, "problems": problems}
