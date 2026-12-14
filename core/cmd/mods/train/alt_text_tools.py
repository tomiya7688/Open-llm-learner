# 図の代替文（U2701）。呼び出し側が渡した事実（種類・題・系列と値・ラベル）から定型の文を作る。
# 図そのものは解析しない。標準ライブラリだけを使う。
# {"責務":{"module":"図の事実を検査し、定型の代替文を作る"},
#  "処理":["_check_kind: 図の種類を検査する","_check_number: 値が有限の数かを検査する","_check_series: 系列の名前・値を検査する","_check_labels: ラベルの数と文字を検査する","_fmt: 数を文の中の表記にする","_series_text: 系列 1 つ分の最大・最小の文を作る","chart_alt_text: 事実から一文の代替文を作る"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math

# 受け付ける図の種類（これ以外は ValueError）
KINDS = ("棒グラフ", "折れ線", "円グラフ")


# {"責務":{"_check_kind":"図の種類が許された語かを検査する"},
#  "処理":["文字列でなければ拒否する","KINDS に無ければ拒否する"],
#  "引数":{"kind":"図の種類の文字列"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"文字列でない・KINDS に無い場合"}}
def _check_kind(kind):
    # 種類は決まった語だけを受け付ける（未知の語で代替文を作らない）
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError("図の種類は 棒グラフ・折れ線・円グラフ のいずれかです")


# {"責務":{"_check_number":"値が有限の数（bool を除く）かを検査する"},
#  "処理":["bool を拒否する","int と float 以外を拒否する","inf と nan を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"数でない・bool・有限でない場合"}}
def _check_number(value, name):
    # bool は int の一種だが、値としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")


# {"責務":{"_check_series":"系列の一覧の名前と値を検査する"},
#  "処理":["空でない list であることを確かめる","各系列は name（空でない文字）と values（list）を持つ","values の各値を _check_number で検査する"],
#  "引数":{"series":"系列の list"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"系列が空・形が違う・名前が空・値が数でない場合"}}
def _check_series(series):
    if not isinstance(series, list) or not series:
        raise ValueError("系列は 1 つ以上の list で指定してください")
    for s in series:
        if not isinstance(s, dict):
            raise ValueError("系列は dict で指定してください")
        name = s.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("系列の name は空でない文字で指定してください")
        values = s.get("values")
        if not isinstance(values, list):
            raise ValueError("系列の values は list で指定してください")
        # 値が無い系列は許す（代替文では「値なし」と書く）
        for v in values:
            _check_number(v, "系列の値")


# {"責務":{"_check_labels":"ラベルの一覧が値の数と合うかを検査する"},
#  "処理":["list であることを確かめる","各ラベルが空でない文字かを確かめる","値を持つ系列の値の数と、ラベルの数が同じかを確かめる"],
#  "引数":{"labels":"ラベルの list","series":"検査済みの系列の list"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"labels が list でない・空のラベル・値の数と合わない場合"}}
def _check_labels(labels, series):
    if not isinstance(labels, list):
        raise ValueError("labels は list で指定してください")
    for lb in labels:
        if not isinstance(lb, str) or not lb.strip():
            raise ValueError("labels の各要素は空でない文字で指定してください")
    # 値を持つ系列は、値と同じ数のラベルが必要（最大・最小のラベルを引くため）
    for s in series:
        if s["values"] and len(s["values"]) != len(labels):
            raise ValueError("labels の数は値の数と同じにしてください")


# {"責務":{"_fmt":"数を代替文の中の表記にする"},
#  "処理":["整数は整数の表記にする","小数で整数の値は整数の表記にする","それ以外は repr の表記にする"],
#  "引数":{"value":"int または float（検査済み）"},
#  "戻り値":"文字列",
#  "エラー":{},
#  "補足":"float の 2.0 は「2」と書く。値は丸めない。"}
def _fmt(value):
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


# {"責務":{"_series_text":"系列 1 つ分の最大と最小の文を作る"},
#  "処理":["値が無ければ「値なし」と書く","最初に現れる最大と最小のラベルと値を引く"],
#  "引数":{"s":"検査済みの系列（name・values）","labels":"検査済みのラベル"},
#  "戻り値":"文字列（句点で終わる）",
#  "エラー":{},
#  "補足":"同じ値が複数あるときは最初に現れた位置を使う。"}
def _series_text(s, labels):
    values = s["values"]
    if not values:
        return "値なし"
    imax = values.index(max(values))
    imin = values.index(min(values))
    return (
        f"最大は{labels[imax]}の{_fmt(values[imax])}、"
        f"最小は{labels[imin]}の{_fmt(values[imin])}"
    )


# {"責務":{"chart_alt_text":"図の事実から定型の代替文を一文で作る"},
#  "処理":["facts が dict であることを確かめる","kind・title・series・labels を検査する","題・種類・系列の名前を並べ、系列ごとに最大と最小の文を続ける"],
#  "引数":{"facts":"{\"kind\": 棒グラフ|折れ線|円グラフ, \"title\": 文字, \"series\": [{\"name\": 文字, \"values\": [数]}], \"labels\": [文字]}"},
#  "戻り値":"代替文の文字列（例: 「売上の棒グラフ。系列は売上。最大は東の120、最小は西の30。」）",
#  "エラー":{"ValueError":"facts が dict でない・種類が未知・題が空・系列が空や不正・値が数でない・ラベルの数が合わない場合"},
#  "補足":"系列が 2 つ以上のときは「系列名は…」を付けて系列ごとに書く。図は解析しない。"}
def chart_alt_text(facts):
    if not isinstance(facts, dict):
        raise ValueError("facts は dict で指定してください")
    _check_kind(facts.get("kind"))
    title = facts.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("題は空でない文字で指定してください")
    series = facts.get("series")
    _check_series(series)
    labels = facts.get("labels")
    _check_labels(labels, series)

    names = "、".join(s["name"] for s in series)
    text = f"{title}の{facts['kind']}。系列は{names}。"
    if len(series) == 1:
        # 系列が 1 つなら、系列の名前を繰り返さず最大と最小だけを書く
        text += _series_text(series[0], labels) + "。"
    else:
        # 系列が複数なら、系列ごとに名前を付けて書く
        for s in series:
            text += f"{s['name']}は{_series_text(s, labels)}。"
    return text
