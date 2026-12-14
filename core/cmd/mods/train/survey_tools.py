# アンケートの集計・意見の集計・外れ値の検出・折れ線グラフ・学習時間の記録・有効数字の表示を行う（U2206）。標準ライブラリだけを使う。
# {"責務":{"survey_tools":"データ分析の純粋な関数を提供する（外部の通信はしない）"},
#  "処理":["件数・割合・クロス集計を作る","複数回答の意見を回答者単位で集計する","四分位の範囲（IQR）で外れ値を検出する","折れ線の SVG を作る","学習時間を記録して日別と合計を返す","有効数字の桁数で数を整形する"],
#  "引数":{},"戻り値":"なし（各関数が結果の辞書や文字列を返す）","副作用":{"ファイル":"なし"}}
import datetime
import math
import re
from decimal import ROUND_HALF_UP, Decimal, localcontext
from xml.sax.saxutils import escape

# 同じパッケージから読む時と、ディレクトリを直接の path に置いて読む時の両方で chart_svg を使えるようにする
try:
    from . import chart_svg
except ImportError:
    import chart_svg

LINE_STROKE = "#4a7fb5"  # 折れ線の色（chart_svg の棒と同じ青）
POINT_RADIUS = 3  # 折れ線の点の半径（px）
MIN_OUTLIER_VALUES = 4  # 四分位を求めるのに必要な最少の件数
MAX_STUDY_MINUTES = 24 * 60  # 一日の学習時間の上限（分）
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")  # 日付の形（YYYY-MM-DD）


# {"責務":{"_check_int":"整数（bool を除く）であり、範囲内かを確かめる"},
#  "処理":["bool と整数以外を拒否する","下限と上限があれば範囲を確かめる"],
#  "引数":{"value":"検査する値","name":"エラーに出す名前","minimum":"下限（省略可）","maximum":"上限（省略可）"},
#  "戻り値":"検査を通った整数（そのまま返す）",
#  "エラー":"整数でない、または範囲外は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _check_int(value, name, minimum=None, maximum=None):
    # bool は int の一種なので、数として扱わないよう除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数だけです")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} は {minimum} 以上にしてください")
    if maximum is not None and value > maximum:
        raise ValueError(f"{name} は {maximum} 以下にしてください")
    return value


# {"責務":{"_check_number":"有限の数（bool を除く）であることを確かめる"},
#  "処理":["bool と数以外を拒否する","NaN と無限大を拒否する"],
#  "引数":{"value":"検査する値","name":"エラーに出す名前"},
#  "戻り値":"検査を通った値（そのまま返す）",
#  "エラー":"数でない、有限でない場合は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _check_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数だけです")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数だけです（NaN や無限大は不可）")
    return value


# {"責務":{"_check_strings":"文字列の列であり、空でないかを確かめる"},
#  "処理":["列が空なら拒否する","各要素が文字列かを確かめる"],
#  "引数":{"items":"検査する列","name":"エラーに出す名前","allow_empty":"空を許すかどうか"},
#  "戻り値":"検査を通った列（list）",
#  "エラー":"空（allow_empty が偽のとき）・文字列でない要素は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _check_strings(items, name, allow_empty=False):
    # 文字列そのものを渡されたら、一字ずつ列として扱ってしまうので拒否する
    if isinstance(items, str) or not isinstance(items, (list, tuple)):
        raise ValueError(f"{name} は列（list）にしてください")
    items = list(items)
    if not items and not allow_empty:
        raise ValueError(f"{name} が空です")
    for item in items:
        if not isinstance(item, str):
            raise ValueError(f"{name} は文字列だけです")
    return items


# {"責務":{"_order_labels":"項目の並び順を決める（指定があればそれ、無ければ最初に出た順）"},
#  "処理":["選択肢の指定があれば重複を拒否して使う","指定が無ければ出現順を集める"],
#  "引数":{"found":"データに出てきた項目の列","choices":"選択肢の列（省略可）"},
#  "戻り値":"並び順の list",
#  "エラー":"選択肢が空・重複、または選択肢にない項目が出た場合は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _order_labels(found, choices):
    if choices is None:
        # 出現順: 同じ項目は最初の一回だけ残す（dict は挿入順を保つ）
        return list(dict.fromkeys(found))
    choices = _check_strings(choices, "選択肢")
    if len(set(choices)) != len(choices):
        raise ValueError("選択肢に重複があります")
    allowed = set(choices)
    for item in found:
        if item not in allowed:
            raise ValueError(f"選択肢にない回答があります: {item}")
    return choices


# {"責務":{"_round_half_up":"数を指定した小数の桁で四捨五入する"},
#  "処理":["十進数に変換して誤差を避ける","半分は絶対値が大きい方へ丸める"],
#  "引数":{"value":"丸める数（有限の数）","places":"小数の桁数（0 以上の整数）"},
#  "戻り値":"丸めた float",
#  "副作用":{"ファイル":"なし"}}
def _round_half_up(value, places):
    # 10 の -places 乗の単位に合わせて丸める
    unit = Decimal(1).scaleb(-places)
    return float(Decimal(repr(float(value))).quantize(unit, rounding=ROUND_HALF_UP))


# {"責務":{"count_answers":"一つ選ぶ回答を件数と割合で集計する"},
#  "処理":["回答を検査し、並び順を決める","項目ごとに件数を数える","件数の割合（%）を小数第一位で四捨五入する"],
#  "引数":{"answers":"各回答者の回答（文字列の列）","choices":"選択肢の並び（省略可。省略時は出現順）"},
#  "戻り値":{"件数合計":"回答の総数（int）","内訳":"項目ごとの辞書の列（項目・件数・割合・表示）"},
#  "エラー":"回答が空、文字列でない、選択肢にない回答は ValueError",
#  "副作用":{"ファイル":"なし"}}
def count_answers(answers, choices=None):
    answers = _check_strings(answers, "回答")
    order = _order_labels(answers, choices)
    total = len(answers)
    counts = {label: 0 for label in order}
    for answer in answers:
        counts[answer] += 1
    rows = []
    for label in order:
        share = _round_half_up(counts[label] * 100 / total, 1)
        rows.append({"項目": label, "件数": counts[label], "割合": share, "表示": f"{share:.1f}%"})
    return {"件数合計": total, "内訳": rows}


# {"責務":{"tally_opinions":"複数回答の意見を、回答者単位で項目ごとに集計する"},
#  "処理":["回答者ごとに項目の重複を除く","項目ごとに選んだ回答者数を数える","回答者数に対する割合（%）を小数第一位で四捨五入する"],
#  "引数":{"responses":"回答者ごとの選んだ項目の列（各要素は文字列の列）","choices":"選択肢の並び（省略可。省略時は出現順）"},
#  "戻り値":{"回答者数":"回答者の人数（int）","内訳":"項目ごとの辞書の列（項目・件数・割合・表示）"},
#  "エラー":"回答者が空、各回答が文字列の列でない、選択肢にない項目は ValueError",
#  "副作用":{"ファイル":"なし"}}
def tally_opinions(responses, choices=None):
    people = []
    for response in responses:
        # 文字列そのものは一つずつ分かれてしまうので、列だけを受け付ける
        if isinstance(response, str) or not isinstance(response, (list, tuple)):
            raise ValueError("各回答は文字列の列にしてください")
        # 同じ回答者が同じ項目を二度選んでも一回として数える
        people.append(set(_check_strings(response, "意見", allow_empty=True)))
    if not people:
        raise ValueError("回答者が空です")
    found = [item for person in people for item in sorted(person)]
    order = _order_labels(found, choices)
    counts = {label: 0 for label in order}
    for item in found:
        counts[item] += 1
    total = len(people)
    rows = []
    for label in order:
        share = _round_half_up(counts[label] * 100 / total, 1)
        rows.append({"項目": label, "件数": counts[label], "割合": share, "表示": f"{share:.1f}%"})
    return {"回答者数": total, "内訳": rows}


# {"責務":{"cross_tab":"二つの項目の組から、行と列のクロス集計表を作る"},
#  "処理":["組を検査する","行と列の出現順を決める","セルの件数と行・列・総数の合計を数える"],
#  "引数":{"pairs":"（行の項目, 列の項目）の組の列"},
#  "戻り値":{"行":"行の項目の列","列":"列の項目の列","表":"行ごとの件数の二次元 list","行合計":"行ごとの合計","列合計":"列ごとの合計","総数":"件数の総数"},
#  "エラー":"組が二つの文字列でない、組が空は ValueError",
#  "副作用":{"ファイル":"なし"}}
def cross_tab(pairs):
    pairs = list(pairs)
    if not pairs:
        raise ValueError("組が空です")
    for pair in pairs:
        # 組は（行, 列）の二つだけを受け付ける
        if isinstance(pair, str) or not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("組は（行, 列）の二つにしてください")
        _check_strings(pair, "クロス集計の項目")
    rows = list(dict.fromkeys(row for row, _ in pairs))
    cols = list(dict.fromkeys(col for _, col in pairs))
    table = [[0] * len(cols) for _ in rows]
    row_index = {label: i for i, label in enumerate(rows)}
    col_index = {label: j for j, label in enumerate(cols)}
    for row, col in pairs:
        table[row_index[row]][col_index[col]] += 1
    row_totals = [sum(line) for line in table]
    col_totals = [sum(table[i][j] for i in range(len(rows))) for j in range(len(cols))]
    return {
        "行": rows,
        "列": cols,
        "表": table,
        "行合計": row_totals,
        "列合計": col_totals,
        "総数": sum(row_totals),
    }


# {"責務":{"_quartile":"整列済みの列から線形補間で四分位の値を求める"},
#  "処理":["位置（p × (n-1)）を求める","前後の二つの値を補間する"],
#  "引数":{"sorted_values":"昇順に並んだ数の列","p":"0 から 1 までの割合（0.25 なら第1四分位）"},
#  "戻り値":"補間した四分位の値（float）",
#  "副作用":{"ファイル":"なし"}}
def _quartile(sorted_values, p):
    # Excel の QUARTILE.INC と同じ、線形補間による位置の決め方
    pos = p * (len(sorted_values) - 1)
    low = math.floor(pos)
    high = math.ceil(pos)
    fraction = pos - low
    return sorted_values[low] + (sorted_values[high] - sorted_values[low]) * fraction


# {"責務":{"iqr_outliers":"四分位の範囲（IQR）で外れ値を検出する"},
#  "処理":["入力を検査する（件数・有限の数・係数）","第1と第3の四分位を求める","下限と上限（Q1 - k×IQR、Q3 + k×IQR）の外にある値を外れ値にする"],
#  "引数":{"values":"数値の列（4件以上）","k":"範囲の幅の係数（省略時 1.5。0 以上の有限の数）"},
#  "戻り値":{"第1四分位":"Q1","第3四分位":"Q3","四分位範囲":"IQR（Q3 - Q1）","下限":"Q1 - k×IQR","上限":"Q3 + k×IQR","外れ値の位置":"外れ値の元の位置（0 始まり）の列","外れ値":"外れ値の値の列"},
#  "エラー":"件数が 4 未満、数でない・有限でない値、k が負や有限でない場合は ValueError",
#  "副作用":{"ファイル":"なし"}}
def iqr_outliers(values, k=1.5):
    values = list(values)
    if len(values) < MIN_OUTLIER_VALUES:
        raise ValueError(f"外れ値の検出には {MIN_OUTLIER_VALUES} 件以上が必要です")
    for value in values:
        _check_number(value, "値")
    _check_number(k, "係数 k")
    if k < 0:
        raise ValueError("係数 k は 0 以上にしてください")
    ordered = sorted(values)
    q1 = _quartile(ordered, 0.25)
    q3 = _quartile(ordered, 0.75)
    iqr = q3 - q1
    lower = q1 - k * iqr
    upper = q3 + k * iqr
    # 元の位置を残す: 同じ値が複数あっても、どの回答かを区別できるようにする
    positions = [i for i, v in enumerate(values) if v < lower or v > upper]
    return {
        "第1四分位": q1,
        "第3四分位": q3,
        "四分位範囲": iqr,
        "下限": lower,
        "上限": upper,
        "外れ値の位置": positions,
        "外れ値": [values[i] for i in positions],
    }


# {"責務":{"line_chart_svg":"表の一列と一列から折れ線グラフの SVG 文字列を作る"},
#  "処理":["入力を chart_svg と同じ規則で検査する","縦の範囲を 0 を含むように決める","各点を区画の中央に置き、点と線と項目名を並べる"],
#  "引数":{"labels":"点の項目名（文字列の列）","values":"点の値（有限の数の列）","title":"図のタイトル（文字列）"},
#  "戻り値":"SVG の文字列（circle の数は values の件数と同じ）",
#  "エラー":"空・長さ違い・NaN・無限大・文字列でないラベルは ValueError",
#  "副作用":{"ファイル":"なし"}}
def line_chart_svg(labels, values, title):
    chart_svg._check_inputs(labels, values)
    # 縦の範囲: 0 を必ず含め、全部同じ値のときは幅 1 にして割り算を避ける
    low = min(0, min(values))
    high = max(0, max(values))
    if high == low:
        high = low + 1
    plot_height = chart_svg.HEIGHT - 2 * chart_svg.MARGIN
    plot_width = chart_svg.WIDTH - 2 * chart_svg.MARGIN
    slot = plot_width / len(values)
    baseline_y = chart_svg.MARGIN + high * plot_height / (high - low)

    points = []
    for i, value in enumerate(values):
        x = chart_svg.MARGIN + slot * (i + 0.5)
        y = chart_svg.MARGIN + (high - value) * plot_height / (high - low)
        points.append((x, y))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{chart_svg.WIDTH}" height="{chart_svg.HEIGHT}" '
        f'viewBox="0 0 {chart_svg.WIDTH} {chart_svg.HEIGHT}">',
        f'<text x="{chart_svg.WIDTH / 2}" y="{chart_svg.TITLE_Y}" text-anchor="middle" font-size="16">'
        f"{escape(title)}</text>",
        # 0 の位置に基準線を引く
        f'<line x1="{chart_svg.MARGIN}" y1="{baseline_y:.2f}" x2="{chart_svg.WIDTH - chart_svg.MARGIN}" '
        f'y2="{baseline_y:.2f}" stroke="#999999"/>',
    ]
    point_text = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    parts.append(f'<polyline points="{point_text}" fill="none" stroke="{LINE_STROKE}" stroke-width="2"/>')
    for (x, y), label in zip(points, labels):
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{POINT_RADIUS}" fill="{LINE_STROKE}"/>')
        # 項目名は下の中央に置く
        parts.append(
            f'<text x="{x:.2f}" y="{chart_svg.HEIGHT - chart_svg.MARGIN + 16}" text-anchor="middle" '
            f'font-size="12">{escape(label)}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


# {"責務":{"_check_study_record":"学習時間の一件（日付と分）を検査する"},
#  "処理":["日付の形（YYYY-MM-DD）と実在する日付かを確かめる","分が 0 から一日分（1440）までの整数かを確かめる"],
#  "引数":{"date":"日付の文字列","minutes":"学習した分数"},
#  "戻り値":"なし",
#  "エラー":"日付の形が違う、実在しない、分が範囲外は ValueError",
#  "副作用":{"ファイル":"なし"}}
def _check_study_record(date, minutes):
    if not isinstance(date, str) or not DATE_PATTERN.match(date):
        raise ValueError("日付は YYYY-MM-DD の形にしてください")
    try:
        datetime.date.fromisoformat(date)
    except ValueError as exc:
        raise ValueError(f"実在しない日付です: {date}") from exc
    _check_int(minutes, "分", minimum=0, maximum=MAX_STUDY_MINUTES)


# {"責務":{"record_study_time":"学習時間の一件を加えた新しい記録の一覧を返す"},
#  "処理":["新しい一件を検査する","既存の記録を変えずに、末尾へ加えた list を作る"],
#  "引数":{"records":"既存の記録（{\"日付\", \"分\"} の辞書の列）","date":"学習した日（YYYY-MM-DD）","minutes":"学習した分数（0 から 1440）"},
#  "戻り値":"一件を加えた新しい list",
#  "エラー":"日付・分が不正、records が辞書の列でない場合は ValueError",
#  "副作用":{"ファイル":"なし（渡された records は変更しない）"},
#  "補足":["記録は利用者が保存する（この関数は保存しない）"]}
def record_study_time(records, date, minutes):
    _check_study_record(date, minutes)
    # 既存の記録を複製して、渡された一覧を書き換えない
    return list(records) + [{"日付": date, "分": minutes}]


# {"責務":{"total_study_time":"学習時間の記録を日別と合計に分けて返す"},
#  "処理":["各記録を検査する","同じ日付の分を足す","日付の昇順に並べ、合計と表示用の文字列を作る"],
#  "引数":{"records":"記録（{\"日付\", \"分\"} の辞書の列）"},
#  "戻り値":{"日別":"日付・分・表示の辞書の列（日付の昇順）","合計":"合計の分（int）","表示":"合計の表示（例: 2時間5分）"},
#  "エラー":"記録が辞書でない、キーが無い、日付・分が不正なら ValueError",
#  "副作用":{"ファイル":"なし"}}
def total_study_time(records):
    by_date = {}
    for record in records:
        if not isinstance(record, dict) or "日付" not in record or "分" not in record:
            raise ValueError("記録は {\"日付\", \"分\"} の辞書にしてください")
        _check_study_record(record["日付"], record["分"])
        by_date[record["日付"]] = by_date.get(record["日付"], 0) + record["分"]
    daily = []
    for date in sorted(by_date):
        daily.append({"日付": date, "分": by_date[date], "表示": _hours_minutes(by_date[date])})
    total = sum(by_date.values())
    return {"日別": daily, "合計": total, "表示": _hours_minutes(total)}


# {"責務":{"_hours_minutes":"分を「○時間○分」の表示に変える"},
#  "処理":["時間と残りの分に分ける","日本語の表示にする"],
#  "引数":{"minutes":"分（0 以上の整数）"},
#  "戻り値":"表示用の文字列",
#  "副作用":{"ファイル":"なし"}}
def _hours_minutes(minutes):
    hours, rest = divmod(minutes, 60)
    return f"{hours}時間{rest}分"


# {"責務":{"format_significant":"数を指定した有効数字の桁数で整形する"},
#  "処理":["入力を検査する","十進数にして、先頭の桁から digits 桁を残して四捨五入する","繰り上がりで桁が増えたら、桁数を保つように一つ下げて丸め直す","指数表記を使わず固定小数の文字列にする"],
#  "引数":{"value":"整形する有限の数","digits":"有効数字の桁数（1 以上の整数）"},
#  "戻り値":"整形した文字列（例: 1200 を 2 桁にすると 1200、0.000123456 を 3 桁にすると 0.000123）",
#  "エラー":"数でない・有限でない値、digits が 1 未満の場合は ValueError",
#  "副作用":{"ファイル":"なし"},
#  "補足":["0 は 0 とだけ表示する（桁を補う小数の 0 は付けない）"]}
def format_significant(value, digits):
    _check_number(value, "値")
    _check_int(digits, "桁数", minimum=1)
    if value == 0:
        return "0"
    # 文字列経由で十進数にし、二進数の誤差を持ち込まない
    number = Decimal(str(value))
    exponent = number.adjusted()
    # 精度を桁数に合わせて広げ、既定の精度で丸めが崩れないようにする
    with localcontext() as ctx:
        ctx.prec = max(28, digits + 5)
        rounded = number.quantize(Decimal(1).scaleb(exponent - digits + 1), rounding=ROUND_HALF_UP)
        # 繰り上がり（9.96 を 2 桁にすると 10 になる）のときは、桁の位置を一つ上げて丸め直す
        if rounded.adjusted() != exponent:
            rounded = number.quantize(
                Decimal(1).scaleb(rounded.adjusted() - digits + 1), rounding=ROUND_HALF_UP
            )
    return format(rounded, "f")
