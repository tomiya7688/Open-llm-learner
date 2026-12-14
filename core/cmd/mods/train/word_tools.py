#!/usr/bin/env python3
# 知識と言葉の部品（俳句の音数・地名の読み方・旧字体と異体字・発音・人名の表記ゆれ・筆順・数式の検査・材料の規格・条例の検索・くずし字・音階）。標準ライブラリだけを使い、辞書は持たない。利用者が渡した表の中で照合する。
# {"責務":{"word_tools":"利用者の表と規則から、言葉に関する照合・数え方・検査を行う"},
#  "処理":["入力を検査して不正なら ValueError にする","利用者の表の中だけで照合する","結果を表示用の文字列と内訳で返す"],
#  "引数":[],"戻り値":[],"副作用":{}}
import re
import unicodedata
from collections.abc import Mapping

# 見出しの照合で無視する区切り（中黒、ハイフン、ピリオド、アポストロフィ）。空白は別に無視する。
KEY_DROP_CHARS = set("・･-‐‑–—.．'’")

# 小書きの仮名。直前の音と一つに数えるので、単独では音数を増やさない（拗音・小書きの母音）。
SMALL_KANA = set("ぁぃぅぇぉゃゅょゎァィゥェォャュョヮ")
# 促音（っ・ッ）、撥音（ん・ン）、長音（ー）。
SOKUON = set("っッ")
HATSUON = set("んン")
CHOON = "ー"

# 仮名の文字コードの範囲（ひらがなとカタカナ）。
HIRAGANA_RANGE = (0x3041, 0x3096)
KATAKANA_RANGE = (0x30A1, 0x30FA)

# 音名（半音ごと）。嬰記号（#）の表記に統一する。
PITCH_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
# 音名の基準（C からの半音数）。
BASE_PITCH = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
# 長音階と自然短音階の音程（半音の列）。
MAJOR_STEPS = (2, 2, 1, 2, 2, 2, 1)
MINOR_STEPS = (2, 1, 2, 2, 1, 2, 2)

# 条例の検索結果で、見つかった語の前後に載せる字数。
KEYWORD_CONTEXT = 20


# {"責務":{"_check_text":"文字列の引数が空でないことを確かめ、NFCに正規化して返す"},"処理":["str か確かめる","前後の空白を除いて中身があるか確かめる","NFCに正規化する"],"引数":{"value":"確かめる値","name":"エラー文に出す引数名"},"戻り値":"NFCに正規化した文字列","副作用":{},"エラー":{"ValueError":"文字列でない、または空の時"}}
def _check_text(value, name):
    if not isinstance(value, str):
        raise ValueError(f"{name}は文字列で指定してください")
    # 空白だけの入力は中身がないので拒否する
    if not value.strip():
        raise ValueError(f"{name}が空です")
    return unicodedata.normalize("NFC", value)


# {"責務":{"_as_table":"対応の表が辞書（Mapping）であることを確かめる"},"処理":["Mapping かどうか確かめる","そのまま返す"],"引数":{"table":"確かめる表","name":"エラー文に出す引数名"},"戻り値":"確かめた表","副作用":{},"エラー":{"ValueError":"辞書でない時"}}
def _as_table(table, name):
    if not isinstance(table, Mapping):
        raise ValueError(f"{name}は辞書（対応の表）で指定してください")
    return table


# {"責務":{"_fold":"照合のために全角半角と大文字小文字の差をなくす"},"処理":["NFKC で互換文字をそろえる","casefold で大文字小文字の差をなくす"],"引数":{"text":"正規化する文字列"},"戻り値":"照合用の文字列","副作用":{},"エラー":{}}
def _fold(text):
    return unicodedata.normalize("NFKC", text).casefold()


# {"責務":{"_normalize_key":"表の見出しを、空白と区切り記号を除いた照合用の形にする"},"処理":["_fold で揃える","空白と KEY_DROP_CHARS の記号を取り除く"],"引数":{"text":"見出しの文字列"},"戻り値":"照合用の見出し","副作用":{},"エラー":{}}
def _normalize_key(text):
    folded = _fold(text)
    return "".join(ch for ch in folded if not ch.isspace() and ch not in KEY_DROP_CHARS)


# {"責務":{"_format_value":"表の値を表示用の文字列にする"},"処理":["一覧の値は「、」で続けて書く","それ以外は str で書く"],"引数":{"value":"表の値"},"戻り値":"表示用の文字列","副作用":{},"エラー":{}}
def _format_value(value):
    if isinstance(value, (list, tuple)):
        return "、".join(str(item) for item in value)
    return str(value)


# {"責務":{"_lookup":"利用者の表から、正規化した見出しが一致する項目を探す"},"処理":["表と見出しを検査する","表の見出しを同じ規則で正規化して比べる","一致した項目を集めて表示用の文字列を作る"],"引数":{"table":"見出しと値の対応の表","key":"探す見出し","label":"表示に使う項目名"},"戻り値":{"found":"一致が一つ以上あるか","matches":"一致した項目の一覧（key と value）","display":"表示用の文字列","breakdown":"一致した項目の一覧（内訳）"},"副作用":{},"エラー":{"ValueError":"表が辞書でない、見出しが空・文字列でない時"}}
def _lookup(table, key, label):
    _as_table(table, "表")
    key_text = _check_text(key, "見出し")
    wanted = _normalize_key(key_text)
    matches = []
    for entry_key, value in table.items():
        # 表の見出しも同じ規則で揃えてから比べる
        if _normalize_key(_check_text(entry_key, "表の見出し")) == wanted:
            matches.append({"key": entry_key, "value": value})
    if not matches:
        return {"found": False, "matches": [], "display": f"{key_text}の{label}は表にありません", "breakdown": []}
    values = "、".join(_format_value(item["value"]) for item in matches)
    return {"found": True, "matches": matches, "display": f"{key_text}の{label}: {values}", "breakdown": matches}


# {"責務":{"_is_kana":"一字がひらがな・カタカナ・長音のどれかを判定する"},"処理":["ひらがなの範囲を見る","カタカナの範囲を見る","長音記号を見る"],"引数":{"ch":"判定する一字"},"戻り値":"仮名なら True","副作用":{},"エラー":{}}
def _is_kana(ch):
    code = ord(ch)
    if HIRAGANA_RANGE[0] <= code <= HIRAGANA_RANGE[1]:
        return True
    if KATAKANA_RANGE[0] <= code <= KATAKANA_RANGE[1]:
        return True
    return ch == CHOON


# {"責務":{"_read_kana":"音数を数える読みの文字列を検査し、空白を除いて返す"},"処理":["文字列として検査する","空白（半角・全角）を取り除く","仮名以外の文字がないか一字ずつ確かめる"],"引数":{"reading":"仮名の読み"},"戻り値":"空白を除いた仮名の文字列","副作用":{},"エラー":{"ValueError":"文字列でない、空、仮名以外の文字がある時"}}
def _read_kana(reading):
    text = _check_text(reading, "読み")
    # 空白は音数に入れないので取り除く
    compact = "".join(ch for ch in text if not ch.isspace())
    if not compact:
        raise ValueError("読みが空です")
    for ch in compact:
        if not _is_kana(ch):
            raise ValueError(f"仮名以外の文字があります: {ch}")
    return compact


# {"責務":{"count_mora":"仮名の読みの音数を、拗音と促音をそれぞれ一つに数えて求める"},"処理":["読みを検査して空白を除く","一字ずつ見て、小書きの仮名は直前の音に含め、促音・撥音・長音・直音は一つに数える","音数と一字ごとの内訳を返す"],"引数":{"reading":"仮名の読み（例: きょう、がっこう）"},"戻り値":{"count":"音数の整数","display":"表示用の文字列（例: 7音）","breakdown":"一字ごとの内訳（char・count・reason）の一覧"},"副作用":{},"エラー":{"ValueError":"読みが不正、仮名以外の文字がある、先頭に小書きの仮名がある時"}}
def count_mora(reading):
    compact = _read_kana(reading)
    count = 0
    breakdown = []
    for ch in compact:
        if ch in SMALL_KANA:
            # 小書きの仮名は直前の音に含まれるので、直前の音がない時は不正とする
            if count == 0:
                raise ValueError(f"先頭に小書きの仮名は使えません: {ch}")
            added = 0
            reason = "直前の音に含める（拗音・小書き）"
        elif ch in SOKUON:
            added = 1
            reason = "促音（一つに数える）"
        elif ch in HATSUON:
            added = 1
            reason = "撥音（一つに数える）"
        elif ch == CHOON:
            added = 1
            reason = "長音（一つに数える）"
        else:
            added = 1
            reason = "直音"
        count += added
        breakdown.append({"char": ch, "count": added, "reason": reason})
    return {"count": count, "display": f"{count}音", "breakdown": breakdown}


# {"責務":{"check_haiku":"句の読みの音数が型どおりかを判定する"},"処理":["句の一覧と型を検査する","句ごとに count_mora で音数を求める","型の音数と比べて判定し、表示用の文字列を作る"],"引数":{"lines":"句の読み（仮名）の一覧","pattern":"句ごとの音数の型（既定は 5・7・5）"},"戻り値":{"ok":"型どおりなら True","counts":"句ごとの音数","expected":"型の音数の一覧","display":"表示用の文字列","breakdown":"句ごとの内訳"},"副作用":{},"エラー":{"ValueError":"句・型が一覧でない、型が1以上の整数でない、句の数と型の数が違う、読みが不正の時"}}
def check_haiku(lines, pattern=(5, 7, 5)):
    if not isinstance(lines, (list, tuple)) or not lines:
        raise ValueError("句は読みの一覧で指定してください")
    if not isinstance(pattern, (list, tuple)) or not pattern:
        raise ValueError("音数の型は一覧で指定してください")
    for number in pattern:
        # 真偽値は整数として扱わない
        if isinstance(number, bool) or not isinstance(number, int) or number < 1:
            raise ValueError("音数の型は1以上の整数で指定してください")
    if len(lines) != len(pattern):
        raise ValueError(f"句の数（{len(lines)}）と型の句数（{len(pattern)}）が違います")
    counts = []
    breakdown = []
    for index, line in enumerate(lines):
        result = count_mora(line)
        counts.append(result["count"])
        breakdown.append({"line": index + 1, "count": result["count"], "detail": result["breakdown"]})
    ok = counts == list(pattern)
    parts = [f"{index + 1}句 {count}音" for index, count in enumerate(counts)]
    if ok:
        verdict = "型どおりです"
    else:
        verdict = "型（" + "・".join(str(number) for number in pattern) + "）と違います"
    return {"ok": ok, "counts": counts, "expected": list(pattern), "display": " / ".join(parts) + "：" + verdict, "breakdown": breakdown}


# {"責務":{"find_place_reading":"利用者の地名の表から地名の読みを探す"},"処理":["地名を検査する","_lookup で表の中を照合する"],"引数":{"name":"地名（例: 大阪府堺市）","table":"地名と読みの対応の表"},"戻り値":"_lookup の結果（found・matches・display・breakdown）","副作用":{},"エラー":{"ValueError":"地名が不正、表が辞書でない時"}}
def find_place_reading(name, table):
    return _lookup(table, name, "読み")


# {"責務":{"find_pronunciation":"利用者の表から語の発音とアクセントを探す"},"処理":["語を検査する","_lookup で表の中を照合する"],"引数":{"word":"語","table":"語と発音・アクセントの対応の表"},"戻り値":"_lookup の結果（found・matches・display・breakdown）","副作用":{},"エラー":{"ValueError":"語が不正、表が辞書でない時"}}
def find_pronunciation(word, table):
    return _lookup(table, word, "発音とアクセント")


# {"責務":{"find_material_standard":"利用者の表から材料の規格の番号を探す"},"処理":["規格の番号を検査する","_lookup で表の中を照合する（空白と区切り記号の差は無視）"],"引数":{"code":"規格の番号（例: JIS G 3101）","table":"規格の番号と内容の対応の表"},"戻り値":"_lookup の結果（found・matches・display・breakdown）","副作用":{},"エラー":{"ValueError":"番号が不正、表が辞書でない時"}}
def find_material_standard(code, table):
    return _lookup(table, code, "規格の内容")


# {"責務":{"find_kuzushi":"利用者の表から、くずし字に対応する候補の字を探す"},"処理":["一字であることを確かめる","_lookup で表の中を照合する"],"引数":{"char":"くずし字の一字（字として入力したもの）","table":"くずし字と候補の字の一覧の対応の表"},"戻り値":"_lookup の結果（found・matches・display・breakdown）","副作用":{},"エラー":{"ValueError":"一字でない、表が辞書でない時"}}
def find_kuzushi(char, table):
    text = _check_text(char, "字")
    if len(text) != 1:
        raise ValueError("字は一字で指定してください")
    return _lookup(table, text, "候補の字")


# {"責務":{"convert_variants":"利用者の表に従い、旧字体や異体字を変換先の字に置き換える"},"処理":["文章と表を検査する","見出しを長い順に並べ、文章の先頭から当てはまる見出しを置き換える","置き換えた位置と字の内訳を集める"],"引数":{"text":"変換する文章","table":"旧字体・異体字（見出し）と変換後の字の対応の表"},"戻り値":{"display":"変換後の文章","breakdown":"置き換えた位置・元の字・変換後の字の一覧"},"副作用":{},"エラー":{"ValueError":"文章が不正、表が辞書でない、見出しや変換後の字が不正な時"}}
def convert_variants(text, table):
    body = _check_text(text, "文章")
    _as_table(table, "表")
    pairs = {}
    for old, new in table.items():
        old_text = _check_text(old, "旧字体・異体字")
        pairs[old_text] = _check_text(new, "変換後の字")
    # 長い見出しから当てはめ、一字の見出しより先に複数字の見出しを使う
    keys = sorted(pairs, key=len, reverse=True)
    out = []
    breakdown = []
    index = 0
    while index < len(body):
        for old in keys:
            if body.startswith(old, index):
                out.append(pairs[old])
                breakdown.append({"index": index, "from": old, "to": pairs[old]})
                index += len(old)
                break
        else:
            # 表にない字はそのまま残す
            out.append(body[index])
            index += 1
    return {"display": "".join(out), "breakdown": breakdown}


# {"責務":{"canonical_name":"人名の綴りの揺れを、利用者の表にある正式な表記に寄せる"},"処理":["綴りを検査する","表の正式な表記と揺れた綴りを索引にする（同じ綴りが二つの正式な表記に属する時は拒否）","綴りを正規化して索引から正式な表記を探す"],"引数":{"name":"人名の綴り","table":"正式な表記と揺れた綴りの一覧の対応の表"},"戻り値":{"found":"正式な表記が見つかったか","canonical":"正式な表記（見つからない時は空文字）","display":"表示用の文字列","breakdown":"入力と正式な表記の対応"},"副作用":{},"エラー":{"ValueError":"綴りが不正、表が辞書でない、揺れた綴りの形が不正、同じ綴りが二つの正式な表記に属する時"}}
def canonical_name(name, table):
    spelling = _check_text(name, "人名")
    _as_table(table, "表")
    index = {}
    for canonical, variants in table.items():
        canon = _check_text(canonical, "正式な表記")
        if isinstance(variants, str):
            variant_list = [variants]
        elif isinstance(variants, (list, tuple)):
            variant_list = list(variants)
        else:
            raise ValueError("揺れた綴りは文字列か文字列の一覧で指定してください")
        for spelled in [canon] + variant_list:
            spelled_text = _check_text(spelled, "揺れた綴り")
            key = _normalize_key(spelled_text)
            # 同じ綴りが別の正式な表記に属すると、どちらか決められないので拒否する
            if key in index and index[key] != canon:
                raise ValueError(f"同じ綴りが二つの正式な表記に属しています: {spelled_text}")
            index[key] = canon
    found = index.get(_normalize_key(spelling))
    if found is None:
        return {"found": False, "canonical": "", "display": f"正式な表記が表にありません（{spelling}）", "breakdown": []}
    return {"found": True, "canonical": found, "display": found, "breakdown": [{"input": spelling, "canonical": found}]}


# {"責務":{"stroke_order":"利用者の表から一字の筆順を求め、画の順に並べる"},"処理":["一字であることを確かめる","_lookup で表の中を照合する","一致が一つだけか確かめ、画の名を画の順に並べる"],"引数":{"char":"筆順を知りたい一字","table":"字と画の名の一覧の対応の表"},"戻り値":{"found":"表にあるか","display":"「1画目 名前」の順の文字列","breakdown":"画の順と画の名の一覧"},"副作用":{},"エラー":{"ValueError":"一字でない、表が辞書でない、表の値が画の一覧でない、同じ字が複数ある時"}}
def stroke_order(char, table):
    text = _check_text(char, "字")
    if len(text) != 1:
        raise ValueError("字は一字で指定してください")
    result = _lookup(table, text, "筆順")
    if not result["found"]:
        return result
    if len(result["matches"]) != 1:
        raise ValueError(f"表に同じ字が複数あります: {text}")
    value = result["matches"][0]["value"]
    if not isinstance(value, (list, tuple)) or not value:
        raise ValueError("筆順は画の名の一覧で指定してください")
    strokes = [_check_text(stroke, "画の名") for stroke in value]
    breakdown = [{"order": index + 1, "stroke": stroke} for index, stroke in enumerate(strokes)]
    display = " ".join(f"{item['order']}画目 {item['stroke']}" for item in breakdown)
    return {"found": True, "display": display, "breakdown": breakdown}


# {"責務":{"check_latex":"LaTeX の数式の記号を検査し、問題がなければそのまま返す"},"処理":["制御文字がないか確かめる","波かっこの対応を見る（\\{ と \\} は数えない）","\\left と \\right の対応を見る","\\begin{環境} と \\end{環境} の対応を見る"],"引数":{"formula":"LaTeX の数式の文字列"},"戻り値":"検査を通った数式の文字列（そのまま）","副作用":{},"エラー":{"ValueError":"空、制御文字がある、波かっこ・\\left\\right・環境の対応が合わない、\\ の後に記号がない時"}}
def check_latex(formula):
    text = _check_text(formula, "数式")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        raise ValueError("制御文字は数式に使えません")
    depth = 0
    left_open = 0
    env_stack = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "{":
            depth += 1
            i += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                raise ValueError("波かっこが対応していません")
            i += 1
        elif ch == "\\":
            j = i + 1
            if j >= n:
                raise ValueError("\\ の後に記号がありません")
            # 英字が続けば制御綴り（例: \frac）、そうでなければ一字の記号（例: \{）として読む
            if text[j].isascii() and text[j].isalpha():
                while j < n and text[j].isascii() and text[j].isalpha():
                    j += 1
            else:
                j += 1
            name = text[i + 1:j]
            if name == "left":
                left_open += 1
            elif name == "right":
                if left_open == 0:
                    raise ValueError("\\right に対応する \\left がありません")
                left_open -= 1
            elif name in ("begin", "end"):
                if j >= n or text[j] != "{":
                    raise ValueError(f"\\{name} の後に環境名がありません")
                close = text.find("}", j)
                if close < 0:
                    raise ValueError(f"\\{name} の環境名の閉じ波かっこがありません")
                env = text[j + 1:close]
                if not env:
                    raise ValueError(f"\\{name} の環境名が空です")
                if name == "begin":
                    env_stack.append(env)
                else:
                    if not env_stack or env_stack[-1] != env:
                        raise ValueError(f"\\end{{{env}}} に対応する \\begin がありません")
                    env_stack.pop()
                j = close + 1
            i = j
        else:
            i += 1
    if depth != 0:
        raise ValueError("波かっこが対応していません")
    if left_open != 0:
        raise ValueError("\\left に対応する \\right がありません")
    if env_stack:
        raise ValueError(f"\\begin{{{env_stack[-1]}}} に対応する \\end がありません")
    return text


# {"責務":{"search_ordinances":"利用者が渡した条例の一覧から、検索語をすべて含む条例を探す"},"処理":["検索語と条例の一覧を検査する","検索語を空白で分け、全角半角と大文字小文字をそろえる","各条例の本文に全ての語があるかを見る","見つかった条例の名前・先頭の位置・前後の字を返す"],"引数":{"keywords":"空白で区切った検索語","records":"条例の一覧（各項目は title と body を持つ辞書）"},"戻り値":"見つかった条例の一覧（title・position・snippet）","副作用":{},"エラー":{"ValueError":"検索語が空、一覧でない、項目が辞書でない、title や body が文字列でない時"}}
def search_ordinances(keywords, records):
    query = _check_text(keywords, "検索語")
    terms = [_fold(term) for term in query.split()]
    if not isinstance(records, (list, tuple)):
        raise ValueError("条例は一覧で指定してください")
    results = []
    for record in records:
        if not isinstance(record, Mapping):
            raise ValueError("条例の項目は辞書で指定してください")
        title = _check_text(record.get("title"), "条例名")
        body = _check_text(record.get("body"), "本文")
        folded = _fold(body)
        positions = []
        for term in terms:
            position = folded.find(term)
            # 一つでも語がなければ、この条例は対象外
            if position < 0:
                break
            positions.append(position)
        else:
            first = positions[0]
            start = max(0, first - KEYWORD_CONTEXT)
            end = min(len(folded), first + len(terms[0]) + KEYWORD_CONTEXT)
            results.append({"title": title, "position": first, "snippet": folded[start:end]})
    return results


# {"責務":{"scale_notes":"主音と音程の列から、音階の音名を並べる"},"処理":["主音の音名を検査し、半音の番号にする","音程の列を検査する（1以上の整数で、合計が12）","主音から音程を足して各音の音名を作る"],"引数":{"tonic":"主音の音名（例: C、Bb、F#）","steps":"音程の列（半音の数、例: MAJOR_STEPS）"},"戻り値":{"display":"音名を空白で続けた文字列","breakdown":"各音の音名と主音からの半音数"},"副作用":{},"エラー":{"ValueError":"主音が不正、音程が不正、合計が12半音でない時"}}
def scale_notes(tonic, steps):
    name = _check_text(tonic, "主音")
    match = re.fullmatch(r"([A-G])([#♯b♭]?)", name)
    if match is None:
        raise ValueError(f"主音の音名が正しくありません: {name}")
    base, accidental = match.groups()
    shift = {"": 0, "#": 1, "♯": 1, "b": -1, "♭": -1}[accidental]
    start = (BASE_PITCH[base] + shift) % 12
    if not isinstance(steps, (list, tuple)) or not steps:
        raise ValueError("音程は一覧で指定してください")
    for step in steps:
        if isinstance(step, bool) or not isinstance(step, int) or not 1 <= step <= 12:
            raise ValueError("音程は1から12までの整数で指定してください")
    if sum(steps) != 12:
        raise ValueError("音程の合計は12半音（1オクターブ）にしてください")
    breakdown = [{"note": PITCH_NAMES[start], "semitones": 0}]
    total = 0
    for step in steps:
        total += step
        breakdown.append({"note": PITCH_NAMES[(start + total) % 12], "semitones": total})
    return {"display": " ".join(item["note"] for item in breakdown), "breakdown": breakdown}
