# 変更の前後のケース別スコアを比べ、許容差を超えて悪化したケースと、稀なケースの劣化を一覧にする回帰ゲート（Issue #88）。標準ライブラリのみを使う。
# {"責務":{"retention_gate":"変更前と変更後のケース別スコアを比べ、許容差を超えた劣化と稀なケースの劣化を判定する純粋関数を置く"},
#  "処理":["入力の型と値を検査する","ケースごとの低下量（before - after）を求める","許容差を超えた低下を降順に並べる","稀なケースで低下が0より大きいものを集める","平均と合否を辞書にまとめて返す"],
#  "引数":{"before":"ケース名から変更前のスコア（0〜1）への辞書","after":"ケース名から変更後のスコア（0〜1）への辞書","tolerance":"許容する低下量（0以上）","rare":"劣化を一切許さないケース名の列（省略可）"},
#  "戻り値":"判定結果の辞書（ok・regressed・rare_regressed・mean_before・mean_after）",
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":"入力の誤りは ValueError"}
import math


# {"責務":{"_check_scores":"スコアの辞書が有限な実数で0〜1の範囲かを検査し、float の辞書にして返す"},
#  "処理":["辞書かを確かめる","空でないかを確かめる","各値が bool でない数で、有限かつ0〜1の範囲かを確かめる","float に変換して新しい辞書を作る"],
#  "引数":{"scores":"検査するスコアの辞書","label":"エラー文に出す名前（before または after）"},
#  "戻り値":"float に変換したスコアの辞書",
#  "副作用":"なし",
#  "エラー":"不正な時は ValueError（日本語）"}
def _check_scores(scores, label):
    # 辞書でない、または空の時は判定できないので拒否する
    if not isinstance(scores, dict):
        raise ValueError(f"{label} はケース名からスコアへの辞書で指定してください")
    if len(scores) == 0:
        raise ValueError(f"{label} が空です。少なくとも1ケースを指定してください")
    checked = {}
    for case, value in scores.items():
        if not isinstance(case, str):
            raise ValueError(f"{label} のケース名は文字列で指定してください")
        # bool は int の派生なので、スコアとしては拒否する
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{label} の {case} のスコアは数で指定してください")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError(f"{label} の {case} のスコアは有限な数で指定してください")
        if number < 0.0 or number > 1.0:
            raise ValueError(f"{label} の {case} のスコアは0以上1以下で指定してください")
        checked[case] = number
    return checked


# {"責務":{"_check_tolerance":"許容差が0以上の有限な数かを検査する"},
#  "処理":["bool でない数かを確かめる","有限かつ0以上かを確かめる","float に変換して返す"],
#  "引数":{"tolerance":"検査する許容差"},
#  "戻り値":"float の許容差",
#  "副作用":"なし",
#  "エラー":"不正な時は ValueError（日本語）"}
def _check_tolerance(tolerance):
    if isinstance(tolerance, bool) or not isinstance(tolerance, (int, float)):
        raise ValueError("tolerance は数で指定してください")
    number = float(tolerance)
    if not math.isfinite(number) or number < 0.0:
        raise ValueError("tolerance は0以上の有限な数で指定してください")
    return number


# {"責務":{"_check_rare":"稀なケースの列を検査し、重複を除いた名前の列にする"},
#  "処理":["None の時は空の列を返す","列でない時は拒否する","各名前が文字列で、before と after の両方にあるかを確かめる","重複を除いて並べる"],
#  "引数":{"rare":"稀なケース名の列またはNone","keys":"before と after に共通するケース名の集合"},
#  "戻り値":"重複を除いて並べたケース名の列",
#  "副作用":"なし",
#  "エラー":"不正な時は ValueError（日本語）"}
def _check_rare(rare, keys):
    if rare is None:
        return []
    if not isinstance(rare, list):
        raise ValueError("rare はケース名の列で指定してください")
    names = []
    for case in rare:
        if not isinstance(case, str):
            raise ValueError("rare のケース名は文字列で指定してください")
        # 判定できないケース名は誤りとして拒否する
        if case not in keys:
            raise ValueError(f"rare のケース {case} は before と after にありません")
        if case not in names:
            names.append(case)
    return sorted(names)


# {"責務":{"check_retention":"変更前後のケース別スコアを比べ、許容差を超えて悪化したケースと稀なケースの劣化を判定する"},
#  "処理":["before と after の型・範囲・キーの一致を検査する","tolerance と rare を検査する","ケースごとの低下量（before - after）を求める","低下量が tolerance を超えたケースを集め、低下量の降順、同じ時はケース名順に並べる","rare のうち低下量が0より大きいケースを集める","平均と ok（regressed と rare_regressed が両方空）を辞書にまとめる"],
#  "引数":{"before":"変更前のケース名からスコアへの辞書","after":"変更後のケース名からスコアへの辞書（before と同じキー）","tolerance":"許容する低下量（0以上の数）","rare":"劣化を一切許さないケース名の列（省略可、None も可）"},
#  "戻り値":{"ok":"regressed と rare_regressed が両方空なら True","regressed":"[{case, drop}] の列（許容差を超えた低下）","rare_regressed":"劣化した稀なケース名の列","mean_before":"変更前の平均","mean_after":"変更後の平均"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":"入力の誤りは ValueError（日本語）"}
def check_retention(before, after, tolerance, rare=None):
    checked_before = _check_scores(before, "before")
    checked_after = _check_scores(after, "after")
    # 比較のため、両方が同じケースを持つことを確かめる
    if set(checked_before) != set(checked_after):
        raise ValueError("before と after のケース名が一致しません")
    limit = _check_tolerance(tolerance)
    rare_names = _check_rare(rare, set(checked_before))

    regressed = []
    for case in checked_before:
        drop = checked_before[case] - checked_after[case]
        # 許容差より大きい低下だけを劣化として数える
        if drop > limit:
            regressed.append({"case": case, "drop": drop})
    regressed.sort(key=lambda item: (-item["drop"], item["case"]))

    # 稀なケースは低下が0より大きければ、許容差に関係なく劣化とする
    rare_regressed = [
        case for case in rare_names
        if checked_before[case] - checked_after[case] > 0.0
    ]

    count = len(checked_before)
    mean_before = sum(checked_before.values()) / count
    mean_after = sum(checked_after.values()) / count
    ok = not regressed and not rare_regressed
    return {
        "ok": ok,
        "regressed": regressed,
        "rare_regressed": rare_regressed,
        "mean_before": mean_before,
        "mean_after": mean_after,
    }
