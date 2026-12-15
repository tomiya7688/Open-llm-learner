# ABC 記法の楽譜を半音単位で移調する純粋関数（U3311）。
# {"責務":{"module":"ABC 記法の音符を読み、半音数だけ移調して音符の一覧と移調後の文字列を返す（外部通信・ファイル・時刻に依存しない）"},
#  "処理":["行ごとに、ヘッダ行（英字1字とコロン）は無視してそのまま保つ","音名（A-G, a-g）と ' , の八度記号を読み、MIDI 番号に直す","半音数を足し、シャープ系の表記で音名と八度を書き直す","休符 z・小節線 |・空白は保つ"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},
#  "エラー":{"TypeError":"text が str でない、または semitones が int でない（bool を含む）","ValueError":"semitones が -24 から 24 の外、アクセント記号（^ _ =）の付いた音、その他の未対応の文字"}}
import re

# ヘッダ行の判定: 行頭の英字 1 字とコロン（X: T: M: L: K: など）
_HEADER_RE = re.compile(r"[A-Za-z]:")

# 音名の文字と、C を 0 とした半音の位置（ C D E F G A B）
_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

# 半音の位置（0 から 11）ごとの（音名, アクセント）。異名同音はシャープ系を使う
_SPELL = [
    ("C", ""), ("C", "^"), ("D", ""), ("D", "^"), ("E", ""), ("F", ""),
    ("F", "^"), ("G", ""), ("G", "^"), ("A", ""), ("A", "^"), ("B", ""),
]

# 許可する移調の範囲（半音単位）
_SEMITONE_LIMIT = 24


# {"責務":{"_render_octave":"音名と八度から、ABC 記法の音符（アクセントを除く）の文字を作る"},
#  "処理":["八度が 1 以上なら小文字にし、超えた分を ' で表す","八度が 0 以下なら大文字にし、不足分を , で表す"],
#  "引数":{"letter":"大文字の音名（A-G）","octave":"八度（大文字は 0、小文字は 1 が基準）"},
#  "戻り値":{"型":"str","例":"C0 は C、C,(-1) は C,、C5 は c、C6 は c'"},
#  "副作用":{"ファイル":"なし"},"エラー":{"なし":"入力は呼び出し側で確かめた値を受け取る"}}
def _render_octave(letter, octave):
    # 小文字は八度 1 が基準なので、1 以上は小文字にして超えた分を ' で表す
    if octave >= 1:
        return letter.lower() + "'" * (octave - 1)
    # 0 以下は大文字にして、不足分を , で表す
    return letter + "," * (-octave)


# {"責務":{"transpose_abc":"ABC 記法の音符を半音単位で移調し、移調後の音符の一覧と ABC 文字列を返す"},
#  "処理":["text と semitones の型と範囲を確かめる","行ごとに、ヘッダ行はそのまま保つ","本文は 1 文字ずつ読み、音名・休符・小節線・空白を処理する","音名は MIDI 番号に直して半音数を足し、シャープ系の音名と八度で書き直す","アクセント記号と未対応の文字は、位置を付けて ValueError にする"],
#  "引数":{"text":"ABC 記法の文字列（ヘッダ行を含んでよい）","semitones":"移調する半音数（整数、-24 から 24）"},
#  "戻り値":{"型":"dict","notes":"移調後の音符の一覧 [{pitch, octave, midi}]（pitch は大文字の音名、midi は C4 = 60）","abc":"移調後の ABC 文字列（休符・小節線・空白・ヘッダは保つ）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"TypeError":"text が str でない、または semitones が int でない（bool と小数は不可）","ValueError":"semitones が -24 から 24 の外、アクセント記号（^ _ =）の付いた音、音名・休符・小節線・空白・ヘッダ以外の文字"}}
def transpose_abc(text, semitones):
    # 型の確認。bool は int の一種なので、先に除外する
    if not isinstance(text, str):
        raise TypeError("text は str が必要です")
    if isinstance(semitones, bool) or not isinstance(semitones, int):
        raise TypeError("semitones は int が必要です（bool と小数は不可）")
    if not -_SEMITONE_LIMIT <= semitones <= _SEMITONE_LIMIT:
        raise ValueError(f"semitones は -24 から 24 の範囲が必要です: {semitones}")

    notes = []
    out = []
    offset = 0  # 行頭の文字位置（エラーの位置表示に使う）
    for line in text.splitlines(keepends=True):
        # ヘッダ行は音として読まず、そのまま保つ
        if _HEADER_RE.match(line):
            out.append(line)
            offset += len(line)
            continue

        i = 0
        while i < len(line):
            ch = line[i]
            pos = offset + i

            # アクセント記号の付いた音は今回の範囲外なので拒否する
            if ch in "^_=":
                raise ValueError(f"アクセント記号 {ch} の付いた音は未対応です（位置 {pos}）")

            # 空白・休符・小節線は音として数えず、そのまま保つ
            if ch == "z" or ch == "|" or ch.isspace():
                out.append(ch)
                i += 1
                continue

            # 音名の文字（A-G は高さ 0、a-g は高さ 1 が基準）
            if ch.upper() in _PC and ch.isalpha():
                # 直後の ' と , を八度の記号として集める
                j = i + 1
                while j < len(line) and line[j] in "',":
                    j += 1
                marks = line[i + 1:j]

                letter = ch.upper()
                base = 0 if ch.isupper() else 1
                octave = base + marks.count("'") - marks.count(",")
                midi = 60 + 12 * octave + _PC[letter]

                # 半音数を足し、移調後の半音の位置と音名（シャープ系）を求める
                new_midi = midi + semitones
                new_pc = (_PC[letter] + semitones) % 12
                new_letter, accent = _SPELL[new_pc]
                # 移調後の八度は、MIDI 番号から C の位置を引いて 12 で割った値（割り切れる）
                new_octave = (new_midi - 60 - new_pc) // 12

                notes.append({"pitch": new_letter, "octave": new_octave, "midi": new_midi})
                out.append(accent + _render_octave(new_letter, new_octave))
                i = j
                continue

            # ' や , の単独、音名以外の文字（長さ・連符・和音など）は、今回は未対応として拒否する
            raise ValueError(f"未対応の文字 {ch!r} があります（位置 {pos}）")

        offset += len(line)

    return {"notes": notes, "abc": "".join(out)}
