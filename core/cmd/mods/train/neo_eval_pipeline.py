# Neo の評価の列を要約し、基準の列との差を判定する純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリと同じフォルダの neo_stats・neo_eval_gate のみ。
# 判断: threshold_stdev は現時点では使わない。None 以外を渡すと、判定の基準がまだ決まっていないため ValueError にする
# 判断: 基準の列（baseline）以外の各列について、基準の列との差（compare の diff）と合併標準偏差で judge する
# 判断: 判定の対象は series の列の順（辞書の挿入順）に並べる。結果の辞書の並びには意味を持たせない
# 判断: 列の名前は文字列だけを受け付け、それ以外は TypeError にする

from __future__ import annotations

from neo_eval_gate import judge
from neo_stats import compare, summarize


# {"責務":{"run_eval":"各列の要約と、基準の列に対する差の判定をまとめて返す"},
#  "処理":["series が辞書か、列の名前が文字列か確かめる","baseline が文字列で series にあるか確かめる","threshold_stdev が None か確かめる","各列を summarize で要約する","基準の列以外の各列を compare で基準と比べ、judge で判定する"],
#  "引数":{"series":"列の名前から数値の列（list）への辞書","baseline":"比べる基準の列の名前（series に必ずある）","threshold_stdev":"使わない。None で指定する"},
#  "戻り値":{"summary":"列の名前から neo_stats.summarize の結果（n・mean・stdev）への辞書","judgements":"基準以外の列の名前から neo_eval_gate.judge の結果（verdict・reason）への辞書"},
#  "副作用":"なし（引数の辞書と列は変えない）",
#  "エラー":{"TypeError":"series が辞書でない時、列の名前が文字列でない時、baseline が文字列でない時、列が list でない時、または値が int・float でない時","ValueError":"baseline が series に無い時（空の series を含む）、threshold_stdev が None 以外の時、列が空の時、値が NaN か無限大の時、基準以外の列が 2 件未満の時"},
#  "補足":["基準の列だけの series では、judgements は空の辞書になる"]}
def run_eval(series: dict[str, list[float]], baseline: str, threshold_stdev: float | None = None) -> dict:
    # 列の集まりは辞書で受け取る
    if not isinstance(series, dict):
        raise TypeError("series は辞書で指定してください")

    # 列の名前は文字列だけ
    for name in series:
        if not isinstance(name, str):
            raise TypeError("列の名前は文字列で指定してください")

    # 基準の列の名前は、series の中にある必要がある
    if not isinstance(baseline, str):
        raise TypeError("baseline は文字列で指定してください")
    if baseline not in series:
        raise ValueError("baseline が series にありません: " + repr(baseline))

    # threshold_stdev はまだ使わないので None だけ受け付ける
    if threshold_stdev is not None:
        if isinstance(threshold_stdev, bool) or not isinstance(threshold_stdev, (int, float)):
            raise TypeError("threshold_stdev は数値か None で指定してください")
        raise ValueError("threshold_stdev は現在使えないため None で指定してください")

    # 各列を要約する（基準の列も含む）
    summary = {}
    for name, values in series.items():
        summary[name] = summarize(values)

    # 基準の列以外を、基準の列と比べて判定する
    judgements = {}
    for name, values in series.items():
        if name == baseline:
            continue
        # 差と合併標準偏差を求め、判定に渡す
        result = compare(values, series[baseline])
        judgements[name] = judge(result["diff"], result["pooled_stdev"])

    return {"summary": summary, "judgements": judgements}
