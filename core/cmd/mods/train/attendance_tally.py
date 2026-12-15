# 出席の集計（U3603）。名前ごとの出欠の列から、参加者ごとの出席回数と出席率、回ごとの出席人数を求める純粋な関数。
# ファイルや外部には触れず、標準ライブラリだけを使う。回の数が揃わない時などは ValueError で止める。
from decimal import Decimal, ROUND_HALF_UP

# 出席を表す記号と真偽値。出席は "o" か True、欠席は "x" か False。
_PRESENT = ("o", True)
_ABSENT = ("x", False)


# {"責務":"出席率を小数第1位（四捨五入）の％の数にする。回の数が 0 なら None を返す",
#  "処理":["回の数が 0 なら None を返す","出席回数を 100 倍して回の数で割り、小数第1位を四捨五入する"],
#  "引数":{"attended":"出席回数","sessions":"回の数"},
#  "戻り値":{"float|None":"小数第1位までの出席率（％）、回の数が 0 なら None"},
#  "エラー":{},
#  "補足":"呼び出し側が回の数を決める"}
def _rate_percent(attended, sessions):
    if sessions == 0:
        return None
    value = Decimal(attended) * 100 / Decimal(sessions)
    return float(value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


# {"責務":"一人分の出欠の列を、出席なら True・欠席なら False の列にする",
#  "処理":["列が list か tuple であることを確かめる","各記号を \"o\"・\"x\"・True・False のどれかとして検査し、真偽値にする"],
#  "引数":{"name":"参加者の名前（エラー文に使う）","marks":"出欠の列"},
#  "戻り値":{"list":"出席なら True、欠席なら False の列"},
#  "エラー":{"ValueError":"列でない、または知らない記号が含まれる場合"},
#  "副作用":{}}
def _normalize_marks(name, marks):
    if not isinstance(marks, (list, tuple)):
        raise ValueError(f"{name} の出欠は list か tuple で指定してください")
    out = []
    for i, m in enumerate(marks):
        # bool は int の一種なので、真偽値は型まで確かめて比べる
        if isinstance(m, bool):
            out.append(m)
        elif isinstance(m, str) and m in ("o", "x"):
            out.append(m == "o")
        else:
            raise ValueError(f"{name} の {i} 番目の出欠 {m!r} は o・x・true・false のどれかで指定してください")
    return out


# {"責務":"名前ごとの出欠を集計し、参加者ごとの出席回数と出席率、回ごとの出席人数を返す",
#  "処理":["入力が辞書で、名前が文字列であることを確かめる","各参加者の出欠の列を真偽値の列にする","列の長さが全て揃っていることを確かめる","参加者ごとに出席回数と出席率（小数第1位）を求める","回ごとに出席した人数を数える"],
#  "引数":{"records":"名前（文字列）から出欠の列（\"o\"・\"x\" または true・false）への辞書"},
#  "戻り値":{"dict":"sessions（回の数）、participants（名前ごとの attended と rate）、per_session（回ごとの出席人数の list）"},
#  "エラー":{"ValueError":"辞書でない、名前が文字列でない、列の長さが揃わない、知らない記号がある場合"},
#  "副作用":{}}
def tally(records):
    if not isinstance(records, dict):
        raise ValueError("出欠は名前から出欠の列への dict で指定してください")
    normalized = {}
    for name, marks in records.items():
        if not isinstance(name, str):
            raise ValueError("名前は文字列で指定してください")
        normalized[name] = _normalize_marks(name, marks)
    lengths = {len(v) for v in normalized.values()}
    if len(lengths) > 1:
        raise ValueError("参加者ごとに回の数が揃っていません")
    sessions = lengths.pop() if lengths else 0
    participants = {}
    for name, marks in normalized.items():
        attended = sum(1 for m in marks if m)
        participants[name] = {"attended": attended, "rate": _rate_percent(attended, sessions)}
    per_session = [
        sum(1 for marks in normalized.values() if marks[i]) for i in range(sessions)
    ]
    return {"sessions": sessions, "participants": participants, "per_session": per_session}
