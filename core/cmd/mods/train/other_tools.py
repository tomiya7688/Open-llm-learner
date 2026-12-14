# その他（U2208）の部品。標準ライブラリだけで書き、外部の接続はしない。
# {"責務":{"module":"入力を受けて検査・集計・照合する部品（ISBN・EAN の検査数字、抽選、問題の採点、在庫の集計、アレルギーの照合、飼料の配合の検査、字幕の時間の移動、宛名の差し込み）を提供する"},
#  "処理":["各部品は入力を検査し、不正なら ValueError を出す","結果は表示用の文字列（表示）と計算の内訳（内訳）で返す","外部の書誌・地図・翻訳・音声の各サービスには接続しない"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"どの部品もファイルを読み書きしない"}}
import random
import re
import unicodedata
from decimal import Decimal, InvalidOperation

# 字幕の時間の書式（HH:MM:SS,mmm）
_SRT_TIME = re.compile(r"^(\d{2}):(\d{2}):(\d{2}),(\d{3})$")
# 宛名の差し込みの欄（{{欄名}}）
_MERGE_FIELD = re.compile(r"\{\{([^{}]+)\}\}")


# {"責務":{"_norm":"照合のために文字列を正規化する（全角半角・大文字小文字・前後の空白）"},
#  "引数":{"text":"元の文字列"},"戻り値":{"normalized":"正規化した文字列"}}
def _norm(text):
    # 全角と半角をそろえ、大文字と小文字を区別しない形にする
    return unicodedata.normalize("NFKC", str(text)).strip().casefold()


# {"責務":{"_is_int":"値が bool を除く整数かを調べる"},"引数":{"v":"調べる値"},"戻り値":{"result":"整数なら True"}}
def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


# {"責務":{"_digits_only":"ハイフンと空白を除いた文字列を返す"},"引数":{"code":"入力の符号"},
#  "戻り値":{"digits":"ハイフン・空白を除いた文字列"},"エラー":{"ValueError":"文字列でない場合"}}
def _digits_only(code):
    if not isinstance(code, str):
        raise ValueError("符号は文字列で渡してください")
    # 区切りのハイフンと空白は検査の対象外にする
    return re.sub(r"[\s\-]", "", code)


# {"責務":{"isbn10_check_digit":"ISBN-10 の先頭9桁から検査数字（0〜9 か X）を求める"},
#  "処理":["9桁の数字を 10 から 2 まで重みを掛けて合計する","合計を 11 で割った余りから検査数字を決める（0 なら 0、それ以外は 11 - 余り、10 なら X）"],
#  "引数":{"nine":"先頭9桁の文字列"},"戻り値":{"check":"検査数字の1文字"},"エラー":{"ValueError":"9桁の数字でない場合"}}
def isbn10_check_digit(nine):
    if not (isinstance(nine, str) and len(nine) == 9 and nine.isdigit()):
        raise ValueError("ISBN-10 の検査数字は、先頭9桁の数字から求めます")
    total = sum(int(c) * w for c, w in zip(nine, range(10, 1, -1)))
    rem = (11 - total % 11) % 11
    # 余りが 10 の時は X にする
    return "X" if rem == 10 else str(rem)


# {"責務":{"isbn13_check_digit":"ISBN-13 の先頭12桁から検査数字を求める"},
#  "処理":["12桁の数字に 1 と 3 を交互に掛けて合計する","10 の倍数になる数字を検査数字にする"],
#  "引数":{"twelve":"先頭12桁の文字列"},"戻り値":{"check":"検査数字（0〜9）の1文字"},"エラー":{"ValueError":"12桁の数字でない場合"}}
def isbn13_check_digit(twelve):
    if not (isinstance(twelve, str) and len(twelve) == 12 and twelve.isdigit()):
        raise ValueError("ISBN-13 の検査数字は、先頭12桁の数字から求めます")
    total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(twelve))
    return str((10 - total % 10) % 10)


# {"責務":{"isbn_check":"ISBN-10 または ISBN-13 の検査数字を確かめ、10 と 13 の相互変換を示す"},
#  "処理":["ハイフンと空白を除き、桁数で ISBN-10 か ISBN-13 かを決める","検査数字を計算して、入力の最後の桁と比べる","有効なら、もう一方の形式（ISBN-10 ⇔ ISBN-13）を内訳に入れる"],
#  "引数":{"code":"ISBN の文字列（ハイフン・空白は任意）"},
#  "戻り値":{"表示":"利用者に見せる結果の文字列","内訳":"形式・有効か・検査数字・変換後の符号"},
#  "エラー":{"ValueError":"桁数が10か13でない、または数字以外を含む場合"},
#  "補足":["書誌データベースへの問い合わせはしない（検査だけを行う）","ISBN-13 は 978・979 の接頭辞のものだけ ISBN-10 に変換できる"]}
def isbn_check(code):
    digits = _digits_only(code)
    # 最後の1桁だけは X を許す（ISBN-10 の検査数字）
    body, last = digits[:-1], digits[-1:]
    if len(digits) == 10:
        if not (body.isdigit() and (last.isdigit() or last.upper() == "X")):
            raise ValueError("ISBN-10 は9桁の数字と最後の検査数字（X を含む）にしてください")
        expected = isbn10_check_digit(body)
        valid = last.upper() == expected
        # 変換後は ISBN-13（978 接頭辞）にする
        converted = "978" + body + isbn13_check_digit("978" + body) if valid else None
        fmt = "ISBN-10"
    elif len(digits) == 13:
        if not digits.isdigit():
            raise ValueError("ISBN-13 は13桁の数字にしてください")
        expected = isbn13_check_digit(body)
        valid = last == expected
        # 978 接頭辞のものだけ ISBN-10 に戻せる
        converted = None
        if valid and body.startswith("978"):
            core = body[3:]
            converted = core + isbn10_check_digit(core)
        fmt = "ISBN-13"
    else:
        raise ValueError("ISBN は10桁か13桁にしてください")
    if valid:
        text = f"{fmt}: 有効（検査数字 {expected}）"
        if converted:
            text += f"、変換後 {converted}"
    else:
        text = f"{fmt}: 無効（検査数字は {expected} のはず）"
    return {
        "表示": text,
        "内訳": {"形式": fmt, "有効": valid, "検査数字": expected, "変換後": converted},
    }


# {"責務":{"ean_check_digit":"EAN-13（JAN）または EAN-8 の数字の並びから検査数字を求める"},
#  "処理":["EAN-13 は左から1と3を交互に、EAN-8 は左から3と1を交互に掛けて合計する","10 の倍数になる数字を検査数字にする"],
#  "引数":{"body":"検査数字を除いた数字の文字列（12桁または7桁）"},"戻り値":{"check":"検査数字（0〜9）の1文字"},
#  "エラー":{"ValueError":"12桁または7桁の数字でない場合"}}
def ean_check_digit(body):
    if not (isinstance(body, str) and body.isdigit() and len(body) in (7, 12)):
        raise ValueError("EAN の検査数字は、7桁（EAN-8）か12桁（EAN-13）の数字から求めます")
    if len(body) == 12:
        total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(body))
    else:
        total = sum(int(c) * (3 if i % 2 == 0 else 1) for i, c in enumerate(body))
    return str((10 - total % 10) % 10)


# {"責務":{"ean_check":"EAN-13（JAN を含む）または EAN-8 の最後の検査数字を確かめる"},
#  "処理":["ハイフンと空白を除き、桁数（8 か 13）を確かめる","検査数字を計算して、最後の桁と比べる"],
#  "引数":{"code":"バーコードの数字の文字列"},
#  "戻り値":{"表示":"利用者に見せる結果の文字列","内訳":"形式・有効か・期待する検査数字"},
#  "エラー":{"ValueError":"桁数が8か13でない、または数字以外を含む場合"},
#  "補足":["画像からの読み取りはしない（数字の列を入力として受ける）"]}
def ean_check(code):
    digits = _digits_only(code)
    if not digits.isdigit() or len(digits) not in (8, 13):
        raise ValueError("EAN は8桁（EAN-8）か13桁（EAN-13・JAN）の数字にしてください")
    expected = ean_check_digit(digits[:-1])
    valid = digits[-1] == expected
    fmt = "EAN-13（JAN）" if len(digits) == 13 else "EAN-8"
    text = f"{fmt}: " + ("有効" if valid else f"無効（検査数字は {expected} のはず）")
    return {"表示": text, "内訳": {"形式": fmt, "有効": valid, "検査数字": expected}}


# {"責務":{"draw_lottery":"申込の一覧から、乱数の種を固定して公平に当選者を抽選する"},
#  "処理":["申込の一覧に重複がないか、当選数が範囲内かを検査する","random.Random(seed) で当選数だけ非復元に抽出する（各申込が同じ確率で選ばれる）","当選を抽出した順、落選を申込の順で並べる"],
#  "引数":{"entries":"申込の識別子（文字列）の一覧（重複不可）","winners":"当選数（0 から申込数まで）","seed":"乱数の種（整数）。同じ種なら同じ結果"},
#  "戻り値":{"当選":"当選者の一覧（抽出した順）","落選":"落選者の一覧（申込の順）","表示":"結果の文字列"},
#  "エラー":{"ValueError":"申込が空、重複がある、当選数や種が範囲外の場合"},
#  "補足":["乱数は Python の標準の乱数生成器（メルセンヌ・ツイスタ）で、暗号用ではない","同じ申込・当選数・種で何度呼んでも結果は変わらない"]}
def draw_lottery(entries, winners, seed):
    if not isinstance(entries, (list, tuple)) or not entries:
        raise ValueError("申込は1件以上の一覧にしてください")
    if not all(isinstance(e, str) and e for e in entries):
        raise ValueError("申込の識別子は空でない文字列にしてください")
    if len(set(entries)) != len(entries):
        raise ValueError("申込の識別子が重複しています")
    if not _is_int(winners) or not (0 <= winners <= len(entries)):
        raise ValueError("当選数は 0 から申込数までの整数にしてください")
    if not _is_int(seed) or seed < 0:
        raise ValueError("乱数の種は 0 以上の整数にしてください")
    # 種を固定した乱数で、当選数だけ重複なく抽出する
    rng = random.Random(seed)
    won = rng.sample(list(entries), winners)
    won_set = set(won)
    # 落選は申込の順に並べる
    lost = [e for e in entries if e not in won_set]
    text = f"申込 {len(entries)} 件のうち {winners} 件を当選（種 {seed}）"
    return {"当選": won, "落選": lost, "表示": text}


# {"責務":{"_same_answer":"問題の正解と回答が同じかを、正規化して調べる"},
#  "処理":["正解が一覧（複数選択）なら、正規化した値の集合で比べる","文字列なら正規化した値で比べる"],
#  "引数":{"expected":"正解（文字列か文字列の一覧）","given":"回答（同じ形）"},"戻り値":{"same":"同じなら True"}}
def _same_answer(expected, given):
    if isinstance(expected, (list, tuple)):
        if not isinstance(given, (list, tuple)):
            return False
        # 複数選択は順序を問わず、重複を除いて比べる
        return {_norm(x) for x in expected} == {_norm(x) for x in given}
    return _norm(expected) == _norm(given)


# {"責務":{"grade_quiz":"問題ごとの正解と回答を照合し、得点と結果の一覧を作る"},
#  "処理":["回答に正解にない問題番号がないかを検査する","問題の順に正解と照合し、未回答は不正解として扱う","配点（既定は1点）を合計して得点と満点を出す"],
#  "引数":{"answer_key":"問題番号から正解（文字列か文字列の一覧）への辞書","responses":"問題番号から回答への辞書（未回答は含めなくてよい）","points":"問題番号から配点（整数）の辞書。省略時は全問1点"},
#  "戻り値":{"得点":"合計点","満点":"配点の合計","正解数":"正解の数","問題数":"問題の数","結果":"問題ごとの {id, 正誤, 回答, 正解} の一覧","表示":"結果の文字列"},
#  "エラー":{"ValueError":"正解が空、回答に問題番号がない、配点が負・整数でない場合"},
#  "補足":["文字列の比較は全角半角・大文字小文字・前後の空白を無視する"]}
def grade_quiz(answer_key, responses, points=None):
    if not isinstance(answer_key, dict) or not answer_key:
        raise ValueError("正解は1問以上の辞書にしてください")
    if not isinstance(responses, dict):
        raise ValueError("回答は辞書にしてください")
    unknown = [k for k in responses if k not in answer_key]
    if unknown:
        raise ValueError(f"正解のない問題番号があります: {unknown[0]}")
    points = points or {}
    for k, v in points.items():
        if k not in answer_key or not _is_int(v) or v < 0:
            raise ValueError("配点は正解のある問題番号ごとの 0 以上の整数にしてください")
    results = []
    score = full = correct = 0
    for qid, expected in answer_key.items():
        p = points.get(qid, 1)
        full += p
        if qid not in responses:
            status = "未回答"
        elif _same_answer(expected, responses[qid]):
            status = "正解"
            score += p
            correct += 1
        else:
            status = "不正解"
        results.append({"id": qid, "正誤": status, "回答": responses.get(qid), "正解": expected})
    text = f"得点 {score} / {full}（正解 {correct} / {len(answer_key)} 問）"
    return {"得点": score, "満点": full, "正解数": correct, "問題数": len(answer_key), "結果": results, "表示": text}


# {"責務":{"summarize_inventory":"入出庫と調整の一覧から、品目ごとの集計と残高の不足を出す"},
#  "処理":["期首の数量を品目ごとに読み、入力の順に残高を更新する","入庫は加算、出庫は減算、調整は符号付きの数量を加える","残高が 0 未満になった所を不足として記録する（残高は 0 未満のままにもする）"],
#  "引数":{"movements":"{品目, 種類（入庫・出庫・調整）, 数量（整数）} の一覧（時系列順）","opening":"品目から期首の数量（整数）の辞書。省略可"},
#  "戻り値":{"表示":"品目ごとの要約の文字列","内訳":"品目ごとの {入庫, 出庫, 調整, 期首, 期末}、不足の一覧"},
#  "エラー":{"ValueError":"種類が不明、数量が整数でない、品目が空の場合"},
#  "補足":["入庫と出庫の数量は 0 以上にする（出庫の数量を負にしない）","不足の記録は、不足になった移動の番号（0 始まり）を含む"]}
def summarize_inventory(movements, opening=None):
    opening = opening or {}
    kinds = {"入庫", "出庫", "調整"}
    items = {}
    shortages = []
    for idx, m in enumerate(movements):
        if not isinstance(m, dict):
            raise ValueError("移動は {品目, 種類, 数量} の辞書にしてください")
        name, kind, qty = m.get("品目"), m.get("種類"), m.get("数量")
        if not isinstance(name, str) or not name:
            raise ValueError("品目は空でない文字列にしてください")
        if kind not in kinds:
            raise ValueError(f"種類は 入庫・出庫・調整 のいずれかにしてください: {kind}")
        if not _is_int(qty):
            raise ValueError("数量は整数にしてください")
        if kind != "調整" and qty < 0:
            raise ValueError("入庫と出庫の数量は 0 以上にしてください")
        # 品目ごとの集計を、初回は期首の数量から始める
        if name not in items:
            start = opening.get(name, 0)
            if not _is_int(start):
                raise ValueError("期首の数量は整数にしてください")
            items[name] = {"入庫": 0, "出庫": 0, "調整": 0, "期首": start, "期末": start}
        rec = items[name]
        if kind == "入庫":
            rec["入庫"] += qty
            rec["期末"] += qty
        elif kind == "出庫":
            rec["出庫"] += qty
            rec["期末"] -= qty
        else:
            rec["調整"] += qty
            rec["期末"] += qty
        # 残高が 0 未満になった時だけ不足として記録する
        if rec["期末"] < 0:
            shortages.append({"品目": name, "移動番号": idx, "残高": rec["期末"]})
    lines = [f"{n}: 入庫 {r['入庫']} / 出庫 {r['出庫']} / 調整 {r['調整']} / 期末 {r['期末']}" for n, r in items.items()]
    if shortages:
        lines.append(f"不足 {len(shortages)} 件")
    return {"表示": "\n".join(lines), "内訳": {"品目": items, "不足": shortages}}


# {"責務":{"check_allergens":"原材料の文字列に、アレルギー物質の表の語が含まれるかを照合する"},
#  "処理":["表の物質名と語の一覧を検査する","原材料の文字列を正規化し、各物質の語が含まれるかを調べる","含まれた物質と、一致した語を物質の表の順に並べる"],
#  "引数":{"ingredients":"原材料の表示の文字列（例: 小麦粉、卵、乳化剤）","master":"物質名から照合する語の一覧への辞書（表は利用者が渡す）"},
#  "戻り値":{"表示":"含まれる物質の要約（含まれなければ「該当なし」）","内訳":"物質名から一致した語の一覧"},
#  "エラー":{"ValueError":"表が空、語が空、原材料が文字列でない場合"},
#  "補足":["部分一致で照合するため、語が別の語の一部である場合は誤って含むと判定される（利用者が表の語を確かめる）","物質の表は法令の一覧を含めず、呼び出し側が渡す"]}
def check_allergens(ingredients, master):
    if not isinstance(ingredients, str):
        raise ValueError("原材料は文字列で渡してください")
    if not isinstance(master, dict) or not master:
        raise ValueError("物質の表は1件以上の辞書にしてください")
    text = _norm(ingredients)
    found = {}
    for name, words in master.items():
        if not isinstance(words, (list, tuple)) or not words:
            raise ValueError(f"物質 {name} の語は1つ以上の一覧にしてください")
        if not all(isinstance(w, str) and w.strip() for w in words):
            raise ValueError(f"物質 {name} の語は空でない文字列にしてください")
        # 語が原材料の文字列に含まれたものだけを記録する
        hits = [w for w in words if _norm(w) in text]
        if hits:
            found[name] = hits
    if found:
        summary = "含む: " + "、".join(f"{n}（{'・'.join(h)}）" for n, h in found.items())
    else:
        summary = "該当なし"
    return {"表示": summary, "内訳": found}


# {"責務":{"check_feed_blend":"飼料の配合の割合（％）の合計と、原料ごとの上下限を検査する"},
#  "処理":["割合と上下限を Decimal に変換し、負の値を不正とする","割合の合計が 100 になるかを確かめる","上下限が指定された原料について、範囲の外を記録する"],
#  "引数":{"blend":"原料名から割合（％、数値）への辞書","limits":"原料名から (下限, 上限) の組への辞書。省略可（省いた原料は上下限を検査しない）"},
#  "戻り値":{"表示":"合否と内訳の要約","内訳":"{合計, 合計が100か, 範囲外の一覧（原料, 割合, 下限, 上限）}"},
#  "エラー":{"ValueError":"割合が数値でない・負である、上下限の組の形が不正、または上限が下限より小さい場合"},
#  "補足":["合計は小数の誤差を避けるため Decimal で比べる","数値の計算は配合の検査だけで、栄養や成分の推算はしない"]}
def check_feed_blend(blend, limits=None):
    limits = limits or {}
    if not isinstance(blend, dict) or not blend:
        raise ValueError("配合は1種類以上の原料の辞書にしてください")
    parsed = {}
    for name, pct in blend.items():
        if isinstance(pct, bool) or not isinstance(pct, (int, float)):
            raise ValueError(f"原料 {name} の割合は数値にしてください")
        try:
            value = Decimal(str(pct))
        except InvalidOperation as e:
            raise ValueError(f"原料 {name} の割合が不正です") from e
        if value < 0:
            raise ValueError(f"原料 {name} の割合は 0 以上にしてください")
        parsed[name] = value
    total = sum(parsed.values(), Decimal(0))
    # 上下限は (下限, 上限) の組で、上限が下限以上のものだけ受け付ける
    out_of_range = []
    for name, value in parsed.items():
        if name not in limits:
            continue
        lo_raw, hi_raw = limits[name]
        lo, hi = Decimal(str(lo_raw)), Decimal(str(hi_raw))
        if hi < lo:
            raise ValueError(f"原料 {name} の上限は下限以上にしてください")
        if value < lo or value > hi:
            out_of_range.append({"原料": name, "割合": str(value), "下限": str(lo), "上限": str(hi)})
    total_ok = total == Decimal(100)
    ok = total_ok and not out_of_range
    if ok:
        text = "合格: 合計 100%、上下限の範囲内"
    else:
        parts = []
        if not total_ok:
            parts.append(f"合計 {total}%（100% にしてください）")
        if out_of_range:
            parts.append(f"範囲外 {len(out_of_range)} 件")
        text = "不合格: " + "、".join(parts)
    return {"表示": text, "内訳": {"合計": str(total), "合計が100か": total_ok, "範囲外": out_of_range}}


# {"責務":{"_parse_srt_time":"字幕の時間の文字列（HH:MM:SS,mmm）をミリ秒に変換する"},
#  "引数":{"text":"時間の文字列"},"戻り値":{"ms":"ミリ秒の整数"},"エラー":{"ValueError":"書式が違う場合"}}
def _parse_srt_time(text):
    m = _SRT_TIME.match(text.strip())
    if not m:
        raise ValueError(f"字幕の時間の書式が不正です: {text}")
    h, mi, s, ms = (int(x) for x in m.groups())
    if mi >= 60 or s >= 60:
        raise ValueError(f"字幕の時間が範囲外です: {text}")
    return ((h * 60 + mi) * 60 + s) * 1000 + ms


# {"責務":{"_format_srt_time":"ミリ秒を字幕の時間の文字列（HH:MM:SS,mmm）に変換する"},
#  "引数":{"ms":"0 以上のミリ秒"},"戻り値":{"text":"HH:MM:SS,mmm の文字列"}}
def _format_srt_time(ms):
    h, rem = divmod(ms, 3600_000)
    mi, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{mi:02d}:{s:02d},{ms:03d}"


# {"責務":{"shift_subtitles":"SRT 形式の字幕の全ての時間を、指定のミリ秒だけずらす"},
#  "処理":["空行で区切って字幕のまとまりを読む（番号・時間・本文の順）","開始と終了の時間にずれを足す","0 ミリ秒より前になる字幕があれば、全体を変えずに ValueError を出す","番号と本文はそのまま残して書き直す"],
#  "引数":{"srt":"SRT 形式の字幕の文字列","offset_ms":"ずらす量（ミリ秒。正なら遅らせ、負なら早める）"},
#  "戻り値":{"表示":"件数の要約の文字列","内訳":{"字幕": "ずらした後の SRT 文字列", "件数": "字幕の数"}},
#  "エラー":{"ValueError":"書式が不正、ずらした結果が負になる、ずらす量が整数でない場合"},
#  "補足":["書き出しの前に全件を検査するので、途中で失敗しても部分的な結果は返さない"]}
def shift_subtitles(srt, offset_ms):
    if not isinstance(srt, str):
        raise ValueError("字幕は文字列で渡してください")
    if not _is_int(offset_ms):
        raise ValueError("ずらす量は整数のミリ秒にしてください")
    # 改行コードをそろえ、空行で字幕のまとまりに分ける
    blocks = [b for b in re.split(r"\n\s*\n", srt.replace("\r\n", "\n").strip()) if b.strip()]
    if not blocks:
        raise ValueError("字幕が1件もありません")
    out = []
    for block in blocks:
        lines = block.split("\n")
        if len(lines) < 2 or "-->" not in lines[1]:
            raise ValueError(f"字幕の形式が不正です: {lines[0] if lines else ''}")
        if not lines[0].strip().isdigit():
            raise ValueError(f"字幕の番号が不正です: {lines[0]}")
        start_s, _, end_s = lines[1].partition("-->")
        start = _parse_srt_time(start_s) + offset_ms
        end = _parse_srt_time(end_s) + offset_ms
        # 負の時間になる字幕は、全体を変えずに失敗させる
        if start < 0 or end < 0:
            raise ValueError(f"ずらした結果、字幕 {lines[0].strip()} が 0 より前になります")
        out.append((lines[0].strip(), start, end, lines[2:]))
    # 検査が済んでから、まとめて書き直す
    rendered = []
    for num, start, end, body in out:
        rendered.append("\n".join([num, f"{_format_srt_time(start)} --> {_format_srt_time(end)}", *body]))
    text = "\n\n".join(rendered) + "\n"
    return {"表示": f"字幕 {len(out)} 件を {offset_ms} ミリ秒ずらしました", "内訳": {"字幕": text, "件数": len(out)}}


# {"責務":{"mail_merge":"テンプレートの {{欄名}} を、各記録の値で置き換えた文書の一覧を作る"},
#  "処理":["テンプレートに使う欄名を集める","各記録に欄名が全て含まれるかを検査する","欄の値を文字列にして置き換え、記録の順に並べる"],
#  "引数":{"template":"欄名を {{欄名}} の形で含む文字列","records":"欄名から値への辞書の一覧"},
#  "戻り値":{"表示":"作成件数の要約の文字列","内訳":"置き換えた文字列の一覧"},
#  "エラー":{"ValueError":"テンプレートが空、記録が空、欄名が記録にない場合"},
#  "補足":["値の書式（日付や金額の形式）は整えない。呼び出し側が文字列で渡す"]}
def mail_merge(template, records):
    if not isinstance(template, str) or not template:
        raise ValueError("テンプレートは空でない文字列にしてください")
    if not isinstance(records, (list, tuple)) or not records:
        raise ValueError("記録は1件以上の一覧にしてください")
    fields = {f.strip() for f in _MERGE_FIELD.findall(template)}
    results = []
    for i, rec in enumerate(records):
        if not isinstance(rec, dict):
            raise ValueError("記録は欄名から値への辞書にしてください")
        missing = sorted(f for f in fields if f not in rec)
        if missing:
            raise ValueError(f"記録 {i} に欄 {missing[0]} がありません")
        # 欄の値を文字列にして、{{欄名}} を置き換える
        results.append(_MERGE_FIELD.sub(lambda m: str(rec[m.group(1).strip()]), template))
    return {"表示": f"{len(results)} 件の文書を作成しました", "内訳": results}
