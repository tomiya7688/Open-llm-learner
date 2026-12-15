# MusicXML の音符の読み取り（U3501）。MusicXML の文字列から、最初の part の音符の列を作る。画像の楽譜は読まない。
# 標準ライブラリの xml.etree だけを使い、ファイルや外部には触れない。
import math
import xml.etree.ElementTree as ET


# 音名として許す文字。MusicXML の step は C から B の大文字一字に限る。
_STEPS = ("C", "D", "E", "F", "G", "A", "B")


# {"責務":"数字の文字列を有限の正の数として読む（長さの読み取りに使う）",
#  "処理":["前後の空白を除いて float に変換する","有限でなく、0 以下の値を ValueError で拒否する"],
#  "引数":{"text":"数字の文字列","name":"エラー文に使う項目名"},
#  "戻り値":{"float":"読み取った正の数"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"数字でない、有限でない、0 以下の場合"}}
def _positive(text, name):
    try:
        v = float(text)
    except (TypeError, ValueError):
        raise ValueError("%s は数字で指定してください: %r" % (name, text))
    if not math.isfinite(v) or v <= 0:
        raise ValueError("%s は 0 より大きい有限の数にしてください: %r" % (name, text))
    return v


# {"責務":"音の高さの変更（alter）を読む。省略時は 0 とし、整数なら int にする",
#  "処理":["alter 要素がなければ 0 を返す","数字として読み、整数なら int、それ以外は float にする","有限でない値を ValueError で拒否する"],
#  "引数":{"pitch":"pitch 要素（ElementTree の Element）"},
#  "戻り値":{"int または float":"半音単位の変更（シャープは 1、フラットは -1）"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"alter が数字でない、有限でない場合"}}
def _alter(pitch):
    text = pitch.findtext("alter")
    if text is None:
        return 0
    try:
        v = float(text.strip())
    except ValueError:
        raise ValueError("alter は数字で指定してください: %r" % text)
    if not math.isfinite(v):
        raise ValueError("alter は有限の数にしてください: %r" % text)
    return int(v) if v.is_integer() else v


# {"責務":"一つの note 要素を、音符の辞書（step・alter・octave・duration・rest）に変換する",
#  "処理":["grace 音符は長さを 0 とし、長さの必須を外す","duration を正の数として読む（grace 以外は必須）","rest なら休符の辞書を返す","pitch の step（A から G）と octave（必須）を読み、alter を加える"],
#  "引数":{"note":"note 要素（ElementTree の Element）"},
#  "戻り値":{"dict":"{\"step\", \"alter\", \"octave\", \"duration\", \"rest\"} の辞書。休符は step と octave が None、rest が True"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"duration が無い・不正、pitch が無い、step が A から G でない、octave が無い・不正な場合"},
#  "補足":["grace 音符は MusicXML の仕様で duration を持たないため、長さ 0 として扱う"]}
def _note(note):
    # grace 音符は duration を持たないのが正しい形なので、長さを 0 にする
    if note.find("grace") is not None:
        duration = 0.0
    else:
        dur = note.findtext("duration")
        if dur is None:
            raise ValueError("note に duration がありません")
        duration = _positive(dur.strip(), "duration")

    # 休符は音の高さを持たない
    if note.find("rest") is not None:
        return {"step": None, "alter": 0, "octave": None, "duration": duration, "rest": True}

    pitch = note.find("pitch")
    if pitch is None:
        raise ValueError("休符でない note に pitch がありません")
    step = (pitch.findtext("step") or "").strip()
    if step not in _STEPS:
        raise ValueError("step は A から G の一字で指定してください: %r" % step)
    octave_text = pitch.findtext("octave")
    if octave_text is None:
        raise ValueError("pitch に octave がありません")
    try:
        octave = int(octave_text.strip())
    except ValueError:
        raise ValueError("octave は整数で指定してください: %r" % octave_text)
    return {"step": step, "alter": _alter(pitch), "octave": octave, "duration": duration, "rest": False}


# {"責務":"MusicXML の文字列から、最初の part に含まれる音符と休符を、出現順の列にして返す",
#  "処理":["文字列でなければ ValueError にする","xml.etree で解析し、不正な XML は ValueError にする","ルートが score-partwise であることを確かめる","最初の part と、その中の measure（1 つ以上）を確かめる","measure 順・note 順に _note で読み、列にする"],
#  "引数":{"xml_text":"MusicXML の文字列（score-partwise の形）"},
#  "戻り値":{"list":"音符の辞書の列。各辞書は {\"step\", \"alter\", \"octave\", \"duration\", \"rest\"}。休符は rest が True"},
#  "副作用":"なし（ファイルや通信はしない）",
#  "エラー":{"ValueError":"文字列でない、不正な XML、ルートが score-partwise でない、part・measure が無い、note の必須要素が欠ける場合"},
#  "補足":["2 つ目以降の part は読まない","measure の無い part は必須要素の欠落として拒否する"]}
def read_notes(xml_text):
    if not isinstance(xml_text, str):
        raise ValueError("xml_text は文字列で指定してください")
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as e:
        raise ValueError("不正な XML です: %s" % e)

    if root.tag != "score-partwise":
        raise ValueError("ルートは score-partwise の MusicXML にしてください: %r" % root.tag)

    parts = root.findall("part")
    if not parts:
        raise ValueError("part がありません")
    part = parts[0]

    measures = part.findall("measure")
    if not measures:
        raise ValueError("measure がありません")

    notes = []
    for measure in measures:
        for note in measure.findall("note"):
            notes.append(_note(note))
    return notes
