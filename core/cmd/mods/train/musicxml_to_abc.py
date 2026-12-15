# MusicXML の音符（musicxml_read の辞書）を ABC 記法の文字列にする（U3507）。標準ライブラリだけで動く。
# {"責務":{"module":"音符の辞書の列を、臨時記号・音名・八度記号・長さの ABC 記法の文字列にする（休符は z）"},
#  "処理":["音符の列と各音符の欄を検査する","休符は z と長さ、音符は臨時記号・音名・八度記号・長さの順に書く","音符を連結して一つの文字列にする"],
#  "引数":{},"戻り値":{},"副作用":{},
#  "エラー":{"ValueError":"音符の列が列でない、音符が辞書でない、欄が欠けた・範囲外・型が違う時"},
#  "補足":["出力は既定の音符の長さを 1/4（L:1/4）として書く。ヘッダ行は付けない","MusicXML の八度 4 を中央の C（ABC の C）とする"]}
from fractions import Fraction

# 音名の並び（大文字の A から G まで）。文字列の部分一致を避けるため、要素ごとの比較に使う
_STEPS = ("A", "B", "C", "D", "E", "F", "G")

# 臨時記号の幅（半音単位）と ABC の表記。MusicXML の alter の値に対応する
_ACCIDENTALS = {2: "^^", 1: "^", 0: "", -1: "_", -2: "__"}

# MusicXML の八度の範囲（0 から 9）
_OCTAVE_MIN = 0
_OCTAVE_MAX = 9

# 長さの分母として許す上限。これを超える分数は近似として拒否する
_MAX_DENOMINATOR = 64


# {"責務":{"_check_int":"整数の欄を検査する（bool は拒否する）"},
#  "処理":["bool と int 以外を拒否する","範囲の外を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に使う欄の名前","low":"最小値","high":"最大値","i":"音符の位置"},
#  "戻り値":{"型":"int","値":"検査を通った値"},
#  "副作用":{},
#  "エラー":{"ValueError":"整数でない、bool、または範囲の外の時"}}
def _check_int(value, name, low, high, i):
    # True や False は整数として扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("音符 %d の %s は整数で指定してください: %r" % (i, name, value))
    if not (low <= value <= high):
        raise ValueError("音符 %d の %s は %d から %d の範囲で指定してください: %d" % (i, name, low, high, value))
    return value


# {"責務":{"_read_duration":"音符の長さ（四分音符を 1 とする正の数）を検査し、分数にする"},
#  "処理":["int と float 以外（bool を含む）を拒否する","有限で正の数か確かめる","分母が上限以内の分数で、元の値と同じかを確かめる","分母が 2 の累乗か確かめる（三連符の 1/3 などは拒否する）"],
#  "引数":{"value":"四分音符を 1 とした長さ（0.5 は八分音符、1.5 は付点四分音符）","i":"音符の位置"},
#  "戻り値":{"型":"Fraction","値":"検査を通った長さ"},
#  "副作用":{},
#  "エラー":{"ValueError":"数でない、0 以下、無限大、分数で正確に表せない、または分母が 2 の累乗でない時"},
#  "補足":["三連符の長さは扱わない（分母 3 を含む値は拒否する）"]}
def _read_duration(value, i):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("音符 %d の duration は数で指定してください: %r" % (i, value))
    if value != value or value in (float("inf"), float("-inf")) or value <= 0:
        raise ValueError("音符 %d の duration は正の有限な数で指定してください: %r" % (i, value))
    # 近い分数に丸め、元の値と一致する時だけ受け付ける
    f = Fraction(value).limit_denominator(_MAX_DENOMINATOR)
    if float(f) != float(value):
        raise ValueError("音符 %d の duration は分数で正確に表せる値で指定してください: %r" % (i, value))
    # 付点まで含め、分母が 2 の累乗の長さだけを書く（分母 3 などは拒否）
    d = f.denominator
    if d & (d - 1) != 0:
        raise ValueError("音符 %d の duration の分母は 2 の累乗で指定してください: %r" % (i, value))
    return f


# {"責務":{"_render_length":"分数の長さを ABC の長さの表記（既定の 1/4 からの倍率）にする"},
#  "処理":["1 なら何も付けない","整数なら数を付ける","分子が 1 なら / と分母を付ける","それ以外は 分子/分母 を付ける"],
#  "引数":{"f":"四分音符を 1 とした長さ（分数）"},
#  "戻り値":{"型":"str","値":"ABC の長さの表記（既定の長さは空文字）"},
#  "副作用":{},"エラー":{}}
def _render_length(f):
    if f == 1:
        return ""
    if f.denominator == 1:
        return str(f.numerator)
    if f.numerator == 1:
        return "/" + str(f.denominator)
    return "%d/%d" % (f.numerator, f.denominator)


# {"責務":{"_render_pitch":"音名と八度から、ABC の音名の文字（臨時記号を除く）を作る"},
#  "処理":["八度 4 以下は大文字と , を八度差の数だけ付ける","八度 5 以上は小文字と ' を八度差の数だけ付ける"],
#  "引数":{"step":"音名（A から G の大文字）","octave":"MusicXML の八度（0 から 9）"},
#  "戻り値":{"型":"str","値":"ABC の音名の文字"},
#  "副作用":{},"エラー":{}}
def _render_pitch(step, octave):
    # 八度 4 の C が ABC の C。八度 3 は C,、八度 5 は c になる
    if octave <= 4:
        return step + "," * (4 - octave)
    return step.lower() + "'" * (octave - 5)


# {"責務":{"_render_note":"音符の辞書一つを ABC 記法の一つの音符（休符を含む）の文字列にする"},
#  "処理":["辞書と長さを検査する","rest が True なら z と長さを返す","音名・八度・臨時記号を検査し、臨時記号・音名・長さの順に並べる"],
#  "引数":{"note":"{step, alter, octave, duration, rest} の辞書（rest 以外の欄は休符では不要）","i":"音符の位置"},
#  "戻り値":{"型":"str","値":"ABC の一つの音符（例: ^F/2, _b2, z）"},
#  "副作用":{},
#  "エラー":{"ValueError":"辞書でない、欄が範囲外や型違いの時"},
#  "補足":["alter が None の時は 0（臨時記号なし）とみなす","alter は -2 から 2 の整数に限る（四分音や三重の臨時記号は拒否）"]}
def _render_note(note, i):
    if not isinstance(note, dict):
        raise ValueError("音符 %d は辞書で指定してください" % i)
    length = _render_length(_read_duration(note.get("duration"), i))
    rest = note.get("rest", False)
    if not isinstance(rest, bool):
        raise ValueError("音符 %d の rest は真偽値で指定してください: %r" % (i, rest))
    # 休符は音名を持たないので、長さだけを付けて z と書く
    if rest:
        return "z" + length
    step = note.get("step")
    if not isinstance(step, str) or step not in _STEPS:
        raise ValueError("音符 %d の step は A から G の大文字で指定してください: %r" % (i, step))
    octave = _check_int(note.get("octave"), "octave", _OCTAVE_MIN, _OCTAVE_MAX, i)
    alter = note.get("alter")
    if alter is None:
        alter = 0
    alter = _check_int(alter, "alter", -2, 2, i)
    return _ACCIDENTALS[alter] + _render_pitch(step, octave) + length


# {"責務":{"to_abc":"MusicXML の音符の列を、ABC 記法の一つの文字列（休符は z）にする"},
#  "処理":["音符の列が list か tuple か確かめる","各音符を _render_note で文字列にする","すべてを連結して返す"],
#  "引数":{"notes":"musicxml_read の音符の辞書の列。各辞書は step・alter・octave・duration・rest を持つ（rest が True の時は音名を使わない）"},
#  "戻り値":{"型":"str","値":"ABC 記法の音符の列（空の列なら空文字）"},
#  "副作用":{},
#  "エラー":{"ValueError":"notes が列でない、または音符が不正な時（音符の位置を含む）"},
#  "補足":["音符の間に空白を入れない。小節線や拍子記号は含まない"]}
def to_abc(notes):
    # 文字列や辞書を音符の列として扱わない
    if not isinstance(notes, (list, tuple)):
        raise ValueError("notes は list か tuple で指定してください")
    return "".join(_render_note(note, i) for i, note in enumerate(notes))
