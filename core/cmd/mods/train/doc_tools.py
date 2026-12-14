# 文書と書式（U2203）。伝票・仕訳の一覧・訪問記録・施術記録・台本のト書き・年譜・事実確認の記録の書式を、templates.py と同じ形（body と slots）のひな形で持つ。条文の参照番号の正規化と、点検期限の警告も行う。
# {"責務":{"module":"書式のひな形の一覧と差し込み、条文の参照番号の正規化、点検期限の警告を標準ライブラリだけで行う"},
#  "処理":["書式は templates.py と同じ形（本文 body と差し込みの語 slots）で持ち、差し込みは本文を一度だけ走査して行う","条文の参照番号は、全角の数字と空白を整えてから「第○条」「第○条第○項」の形を検査する","点検期限は、基準日からの残り日数で区分し、警告の一覧と表示用の文字列を返す"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"モジュールは定数と関数を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"各関数の説明を参照"}}
import datetime
import re
import unicodedata

# 差し込みの語の形（{語} の形。templates.py と同じ規則）
_SLOT_RE = re.compile(r"\{([^{}\s]+)\}")

# 条文の参照番号の形（半角に直した後で「第○条」か「第○条第○項」に一致する）
_ARTICLE_RE = re.compile(r"第([0-9]+)条(?:第([0-9]+)項)?")

# 日付の文字列の形（YYYY-MM-DD）
_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")

# 書式のひな形の一覧。各項目は本文（body）と差し込みの語（slots）を持つ（templates.TEMPLATES と同じ形）
DOC_TEMPLATES = {
    "伝票": {
        "body": "# 伝票\n\n日付：{日付}\n伝票番号：{伝票番号}\n摘要：{摘要}\n金額：{金額}\n担当：{担当}\n",
        "slots": ("日付", "伝票番号", "摘要", "金額", "担当"),
    },
    "仕訳の一覧": {
        "body": "# 仕訳の一覧\n\n期間：{期間}\n\n{仕訳}\n",
        "slots": ("期間", "仕訳"),
    },
    "訪問記録": {
        "body": "# 訪問記録\n\n日付：{日付}\n訪問先：{訪問先}\n担当：{担当}\n目的：{目的}\n内容：{内容}\n次回：{次回}\n",
        "slots": ("日付", "訪問先", "担当", "目的", "内容", "次回"),
    },
    "施術記録": {
        "body": "# 施術記録\n\n日付：{日付}\n施術者：{施術者}\n対象：{対象}\n施術内容：{施術内容}\n経過：{経過}\n次回：{次回}\n",
        "slots": ("日付", "施術者", "対象", "施術内容", "経過", "次回"),
    },
    "台本のト書き": {
        "body": "# 台本\n\n場面：{場面}\n\nト書き：{ト書き}\n\n台詞：{台詞}\n",
        "slots": ("場面", "ト書き", "台詞"),
    },
    "年譜": {
        "body": "# 年譜\n\n氏名：{氏名}\n\n{年譜}\n",
        "slots": ("氏名", "年譜"),
    },
    "事実確認の記録": {
        "body": "# 事実確認の記録\n\n件名：{件名}\n確認日：{確認日}\n確認者：{確認者}\n事実：{事実}\n根拠：{根拠}\n結果：{結果}\n",
        "slots": ("件名", "確認日", "確認者", "事実", "根拠", "結果"),
    },
}


# {"責務":{"list_format_names":"書式の名前の一覧を返す"},
#  "処理":["書式の一覧の名前を、登録の順に並べて返す"],
#  "引数":{},
#  "戻り値":{"型":"list","内容":"書式の名前（str）の一覧"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def list_format_names():
    # 登録の順に名前を並べる（辞書の挿入順）
    return list(DOC_TEMPLATES.keys())


# {"責務":{"render_document":"書式のひな形に差し込みの語の値を入れて、完成した文字列を作る"},
#  "処理":["名前が書式の一覧にあるか調べ、無ければ ValueError","values が辞書か調べる","本文の {語} を一度の走査で値に置き換え、欠けた語があれば ValueError"],
#  "引数":{"name":"書式の名前（DOC_TEMPLATES の鍵）","values":"差し込みの語から値（文字列）への辞書。余分な鍵は無視する"},
#  "戻り値":{"型":"str","内容":"差し込みを終えた本文"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"name が未知の時、values が辞書でない時、差し込みの語が values に無い時、値が文字列でない時"}}
def render_document(name, values):
    # 未知の名前は本文を作れないので拒否する
    if not isinstance(name, str) or name not in DOC_TEMPLATES:
        raise ValueError("未知の書式の名前です: %r" % (name,))
    if not isinstance(values, dict):
        raise ValueError("values は辞書にしてください")

    body = DOC_TEMPLATES[name]["body"]

    # 本文の語を一度だけ走査し、差し込んだ値の中の {語} は再び置き換えない（templates.render と同じ規則）
    def _replace(match):
        slot = match.group(1)
        if slot not in values:
            raise ValueError("差し込みの語 %r の値がありません" % slot)
        value = values[slot]
        if not isinstance(value, str):
            raise ValueError("差し込みの語 %r の値は文字列にしてください" % slot)
        return value

    return _SLOT_RE.sub(_replace, body)


# {"責務":{"normalize_article_ref":"条文の参照番号を検査し、「第○条」または「第○条第○項」の形に正規化する"},
#  "処理":["文字列でない時は ValueError","全角の数字・記号を半角にし、空白を取り除く","「第○条」「第○条第○項」の形に一致しなければ ValueError","条と項の番号が1以上か調べ、表示用の形を組み立てる"],
#  "引数":{"text":"条文の参照番号の文字列（例: 第12条第2項、第１２条第２項）"},
#  "戻り値":{"型":"dict","内容":{"表示":"正規化した文字列（例: 第12条第2項）","条":"条の番号（int）","項":"項の番号（int）。項が無い時は None"}},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"text が文字列でない時、形に一致しない時、条または項が0の時"}}
def normalize_article_ref(text):
    if not isinstance(text, str):
        raise ValueError("条文の参照番号は文字列にしてください")
    # 全角の数字を半角にし、空白を取り除いてから形を調べる
    flat = re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))
    match = _ARTICLE_RE.fullmatch(flat)
    if match is None:
        raise ValueError("条文の参照番号は「第○条」または「第○条第○項」の形にしてください: %r" % (text,))
    article = int(match.group(1))
    paragraph = int(match.group(2)) if match.group(2) is not None else None
    if article < 1 or (paragraph is not None and paragraph < 1):
        raise ValueError("条と項の番号は1以上にしてください: %r" % (text,))
    # 表示用の形を組み立てる（先頭の0は int にした時点で消える）
    display = "第%d条" % article
    if paragraph is not None:
        display += "第%d項" % paragraph
    return {"表示": display, "条": article, "項": paragraph}


# {"責務":{"check_deadlines":"点検期限の一覧を基準日と比べ、期限切れ・本日・期限が近いものを警告として返す"},
#  "処理":["基準日と各期限を日付にし、不正なら ValueError","残り日数（期限 - 基準日）を求め、負なら期限切れ、0なら本日が期限、warn_days 以内なら期限が近い、それ以外は警告に含めない","残り日数の少ない順（同じ時は名前順）に並べ、表示用の文字列を組み立てる"],
#  "引数":{"items":"(名前, 期限) の組の一覧。期限は date か YYYY-MM-DD の文字列","base_date":"基準日（date か YYYY-MM-DD の文字列）","warn_days":"警告を出す残り日数の上限（0以上の整数）"},
#  "戻り値":{"型":"dict","内容":{"基準日":"基準日（YYYY-MM-DD）","警告":"名前・期限・残り日数・区分を持つ dict の一覧","表示":"警告の一覧を並べた文字列（無い時は期限の警告はありません）"}},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"items が組の一覧でない時、名前が空の時、日付が不正な時、warn_days が0以上の整数でない時"}}
def check_deadlines(items, base_date, warn_days):
    base = _to_date(base_date, "基準日")
    # 真偽値は整数として扱わない（True を 1 と誤認しないため）
    if isinstance(warn_days, bool) or not isinstance(warn_days, int) or warn_days < 0:
        raise ValueError("warn_days は0以上の整数にしてください")
    if not isinstance(items, (list, tuple)):
        raise ValueError("items は (名前, 期限) の組の一覧にしてください")

    warnings = []
    for entry in items:
        if not isinstance(entry, (list, tuple)) or len(entry) != 2:
            raise ValueError("items の各要素は (名前, 期限) の組にしてください: %r" % (entry,))
        name, due_raw = entry
        if not isinstance(name, str) or not name.strip():
            raise ValueError("点検の名前は空でない文字列にしてください")
        due = _to_date(due_raw, "期限")

        # 残り日数（期限の日 - 基準日）で区分を決める
        days_left = (due - base).days
        if days_left < 0:
            kind = "期限切れ"
        elif days_left == 0:
            kind = "本日が期限"
        elif days_left <= warn_days:
            kind = "期限が近い"
        else:
            # 警告の範囲より先の期限は含めない
            continue
        warnings.append({"名前": name, "期限": due.isoformat(), "残り日数": days_left, "区分": kind})

    # 残り日数の少ない順、同じ時は名前順に並べる（結果を決まった順にする）
    warnings.sort(key=lambda w: (w["残り日数"], w["名前"]))

    lines = []
    for w in warnings:
        if w["残り日数"] < 0:
            detail = "%d日超過" % -w["残り日数"]
        else:
            detail = "残り%d日" % w["残り日数"]
        lines.append("%s：期限 %s（%s・%s）" % (w["名前"], w["期限"], w["区分"], detail))
    display = "\n".join(lines) if lines else "期限の警告はありません"
    return {"基準日": base.isoformat(), "警告": warnings, "表示": display}


# {"責務":{"_to_date":"日付の値（date か YYYY-MM-DD の文字列）を date にする"},
#  "処理":["datetime は日付として扱わないので ValueError","date はそのまま返す","文字列は YYYY-MM-DD の形を調べてから date にし、不正なら ValueError"],
#  "引数":{"value":"日付の値","label":"エラーの文に出す項目の名前（例: 基準日）"},
#  "戻り値":{"型":"date","内容":"変換した日付"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"日付として扱えない値、または形が不正な文字列の時"}}
def _to_date(value, label):
    # datetime は date の子なので、先に拒否して時刻の混入を防ぐ
    if isinstance(value, datetime.datetime):
        raise ValueError("%sは日付か YYYY-MM-DD の文字列にしてください" % label)
    if isinstance(value, datetime.date):
        return value
    if isinstance(value, str) and _DATE_RE.fullmatch(value):
        try:
            return datetime.datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            # 形は合うが存在しない日付（例: 2026-02-30）
            raise ValueError("%sが存在しない日付です: %r" % (label, value))
    raise ValueError("%sは日付か YYYY-MM-DD の文字列にしてください: %r" % (label, value))
