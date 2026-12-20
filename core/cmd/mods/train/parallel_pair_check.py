# 翻訳の対訳データ（原文と訳文の組）の対応を検査する（D08）。標準ライブラリだけを使う純粋な関数。
# 外部への通信・ファイルの読み書き・状態の保存は行わない。問題の一覧を返すだけで、除外は呼び出し側が決める。
# {"責務":{"module":"対訳データの組について、空の文・長さ比の超過・重複を検出して問題の文字列を返す"},
#  "処理":["_check_arguments: pairs と max_ratio の型と値を確かめる","check_pairs: 組ごとに空・長さ比を検査し、重複を検出する"],
#  "補足":"判定には前後の空白を除いた文字列を使う。長さは文字数（len）で比べる。"}

import math
import numbers


# {"責務":{"_check_arguments":"check_pairs の引数の型と値が正しいかを確かめ、不正なら拒否する"},
#  "処理":["pairs が list か tuple か確かめる","各要素が長さ 2 の list か tuple で、中身が str か確かめる","max_ratio が有限の数（bool を除く）で 1 以上か確かめる"],
#  "引数":{"pairs":"検査する対訳の組の列","max_ratio":"許される長さ比の上限"},
#  "戻り値":"なし",
#  "エラー":"型が違う、組の形が違う、max_ratio が 1 未満または有限でない時は ValueError"}
def _check_arguments(pairs, max_ratio):
    # 列以外（文字列や辞書など）は、組の並びとして扱えないので拒否する
    if not isinstance(pairs, (list, tuple)):
        raise ValueError("pairs は list か tuple で指定してください")
    for index, pair in enumerate(pairs):
        # 組は（原文, 訳文）の二要素だけを受け付ける
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("pairs[%d] は（原文, 訳文）の二要素にしてください" % index)
        if not isinstance(pair[0], str) or not isinstance(pair[1], str):
            raise ValueError("pairs[%d] の原文と訳文は str で指定してください" % index)
    # bool は数として扱わない（True を 1 として通さない）
    if isinstance(max_ratio, bool) or not isinstance(max_ratio, numbers.Real):
        raise ValueError("max_ratio は数で指定してください")
    if not math.isfinite(max_ratio) or max_ratio < 1:
        # 長さ比は必ず 1 以上なので、1 未満の上限はすべての組を不正にしてしまう
        raise ValueError("max_ratio は 1 以上の有限の数にしてください")


# {"責務":{"check_pairs":"対訳データの組を検査し、問題の文字列のリストを返す"},
#  "処理":["引数の型と値を確かめる","各組の原文と訳文の空を確かめる","両方が空でなければ長さ比の上限を確かめる","前後の空白を除いた組が以前に現れていれば重複として記録する"],
#  "引数":{"pairs":"（原文 str, 訳文 str）の列","max_ratio":"許される長さ比（長い方/短い方）の上限。既定は 4.0"},
#  "戻り値":{"問題の一覧":"問題の文字列のリスト。問題がなければ空のリスト"},
#  "エラー":"引数の型や値が不正な時は ValueError。検査の結果の問題は例外にせず一覧に入れる",
#  "補足":"一つの組から複数の問題が出ることがある。空の文がある組は長さ比の検査を省く。"}
def check_pairs(pairs, max_ratio=4.0):
    _check_arguments(pairs, max_ratio)

    problems = []
    # 既に現れた組（前後の空白を除いた形）を記録し、重複を見つける
    seen = {}

    for index, (source, target) in enumerate(pairs):
        number = index + 1
        source_text = source.strip()
        target_text = target.strip()

        # 空の文は学習に使えないので、原文と訳文をそれぞれ確かめる
        source_empty = source_text == ""
        target_empty = target_text == ""
        if source_empty:
            problems.append("%d 件目: 原文が空です" % number)
        if target_empty:
            problems.append("%d 件目: 訳文が空です" % number)

        # 片方でも空なら長さ比は意味がないので、この組の比の検査は省く
        if not source_empty and not target_empty:
            longer = max(len(source_text), len(target_text))
            shorter = min(len(source_text), len(target_text))
            ratio = longer / shorter
            if ratio > max_ratio:
                problems.append(
                    "%d 件目: 長さ比 %.2f が上限 %g を超えています" % (number, ratio, max_ratio)
                )

        # 同じ組が以前にもあれば重複とする。空の組は重複の対象にしない（空の指摘で足りるため）
        if not source_empty and not target_empty:
            key = (source_text, target_text)
            if key in seen:
                problems.append(
                    "%d 件目: %d 件目と同じ組です（重複）" % (number, seen[key])
                )
            else:
                seen[key] = number

    return problems
