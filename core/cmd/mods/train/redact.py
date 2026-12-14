# 個人情報（電話番号・メールアドレス・郵便番号）を見つけて伏せ字にする関数（U1904）。
# 標準ライブラリの re だけを使い、入力の文字列を外部へ送らない。
import re


# {"責務":{"パターン":"電話・メール・郵便番号の検出規則を定義する"},
#  "処理":["種類ごとに正規表現を並べる","前後に数字や記号が続く場合は一致させない（年号・金額の誤検出を防ぐ）"],
#  "引数":{},"戻り値":{"型":"なし（モジュール内の定数）"},"副作用":{},"補足":{"順序":"先に並べた種類ほど優先し、重なった箇所は後の種類を捨てる"}}
_PHONE = re.compile(
    r"(?<![\d-])0(?:[789]0-?\d{4}-?\d{4}|\d{1,4}-\d{1,4}-\d{4}|\d{9})(?![\d-])"
)
_EMAIL = re.compile(
    r"(?<![A-Za-z0-9._%+\-])[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}(?![A-Za-z0-9.\-])"
)
_POSTAL = re.compile(
    r"〒\s?\d{3}-?\d{4}(?![\d-])|(?<![\d-])\d{3}-\d{4}(?![\d-])"
)

# {"責務":{"種類表":"検出順に（種類名, パターン）を並べる"},
#  "処理":["メール、電話、郵便番号の順に並べる"],
#  "引数":{},"戻り値":{"型":"なし（モジュール内の定数）"},"副作用":{}}
_RULES = (
    ("email", _EMAIL),
    ("phone", _PHONE),
    ("postal", _POSTAL),
)


# {"責務":{"find_personal":"text の中の電話番号・メール・郵便番号の位置と種類を一覧にする"},
#  "処理":["種類ごとに全一致を集める","重なる箇所は先に見つかった種類を残し、後のものを捨てる","開始位置の昇順に並べる"],
#  "引数":{"text":"調べる文字列（str）"},
#  "戻り値":{"型":"list","要素":"{start: 開始位置, end: 終了位置（含まない）, kind: phone・email・postal のいずれか}"},
#  "副作用":{},"エラー":{"例外":"text が str でない場合は TypeError になる"},
#  "補足":{"空の入力":"空の文字列なら空の list を返す"}}
def find_personal(text):
    found = []
    taken = []  # 採用済みの区間（start, end）
    for kind, pattern in _RULES:
        for m in pattern.finditer(text):
            start, end = m.span()
            # 既に採用した区間と重なる場合は、先の種類を優先して捨てる
            if any(start < e and s < end for s, e in taken):
                continue
            taken.append((start, end))
            found.append({"start": start, "end": end, "kind": kind})
    found.sort(key=lambda item: item["start"])
    return found


# {"責務":{"mask":"text の中の個人情報の箇所を「＊」に置き換える"},
#  "処理":["find_personal で箇所を集める","後ろから順に一つずつ「＊」へ置き換える（位置がずれないように）"],
#  "引数":{"text":"伏せる対象の文字列（str）"},
#  "戻り値":{"型":"tuple","要素":"(masked, count): 伏せ字後の文字列と、伏せた件数（int）"},
#  "副作用":{},"エラー":{"例外":"text が str でない場合は TypeError になる"},
#  "補足":{"件数":"一箇所は長さに関係なく「＊」一つに置き換える"}}
def mask(text):
    spans = find_personal(text)
    masked = text
    for item in reversed(spans):
        masked = masked[:item["start"]] + "＊" + masked[item["end"]:]
    return masked, len(spans)
