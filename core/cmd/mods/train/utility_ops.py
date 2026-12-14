# 補助機能（単位換算・和暦・表記の検査・伏せ字・差分・写真の位置の削除・年表・GeoJSON と STL の要約）を、学習の要求の op として呼べるようにする入口（U1911）。
# {"責務":{"module":"U1901〜U1909 の部品を、要求の辞書から呼べる op にまとめる。学習の状態や資源には触れない",
#  "処理":["要求の型と範囲を検査する","部品の関数に渡し、結果の辞書を返す","部品の ValueError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"各 op の要求の辞書（op ごとの形は各関数の説明を参照）"},
#  "戻り値":{"各 op":"結果の辞書（例: utility_unit は value、utility_terms は found）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import base64
import binascii
import datetime

import doc_diff
import exif_strip
import geojson_summary
import redact
import stl_summary
import term_check
import timeline
import trainer
import unit_convert
import wareki

# 写真の位置の削除で受け付ける base64 の文字列の大きさの上限（学習の要求の上限と同じ 1 MiB に合わせる）。
EXIF_B64_MAX = 1 << 20


def _need_str(req, key):
    # {"責務":{"_need_str":"要求の項目が文字列かを検査する"},
    #  "処理":["項目の値が文字列かを確かめる"],
    #  "引数":{"req":"要求の辞書","key":"項目の名前"},
    #  "戻り値":"検査を通った文字列",
    #  "副作用":"なし",
    #  "エラー":"文字列でない時は trainer.InputError"}
    value = req.get(key)
    if not isinstance(value, str):
        raise trainer.InputError(f"{key} は文字列で指定してください")
    return value


def _need_int(req, key):
    # {"責務":{"_need_int":"要求の項目が整数（真偽値を除く）かを検査する"},
    #  "処理":["項目の値が int で、bool でないかを確かめる"],
    #  "引数":{"req":"要求の辞書","key":"項目の名前"},
    #  "戻り値":"検査を通った整数",
    #  "副作用":"なし",
    #  "エラー":"整数でない時は trainer.InputError"}
    value = req.get(key)
    if isinstance(value, bool) or not isinstance(value, int):
        raise trainer.InputError(f"{key} は整数で指定してください")
    return value


def _call(func, *args):
    # {"責務":{"_call":"部品の関数を呼び、ValueError を trainer.InputError に言い換える"},
    #  "処理":["関数を引数つきで呼ぶ","ValueError は同じ文言の trainer.InputError にして送出する"],
    #  "引数":{"func":"呼ぶ部品の関数","args":"関数に渡す引数"},
    #  "戻り値":"関数の戻り値",
    #  "副作用":"部品の副作用に従う（この関数自身は何もしない）",
    #  "エラー":"ValueError を trainer.InputError に言い換える"}
    try:
        return func(*args)
    except trainer.InputError:
        raise
    except ValueError as exc:
        raise trainer.InputError(str(exc))


def utility_unit_op(req):
    # {"責務":{"utility_unit_op":"要求の value を src から dst へ単位換算し、結果を返す（op: utility_unit）"},
    #  "処理":["value が数（真偽値を除く）かを検査する","src と dst は文字列かを検査する","unit_convert.convert に渡す"],
    #  "引数":{"req":"value（数）・src（元の単位）・dst（換算後の単位）"},
    #  "戻り値":{"value":"換算後の数"},
    #  "副作用":"なし",
    #  "エラー":"入力の誤り・種類の違う単位・未知の単位は trainer.InputError"}
    value = req.get("value")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise trainer.InputError("value は数で指定してください")
    src = _need_str(req, "src")
    dst = _need_str(req, "dst")
    return {"value": _call(unit_convert.convert, value, src, dst)}


def utility_wareki_op(req):
    # {"責務":{"utility_wareki_op":"西暦を和暦の表記に、または和暦を西暦の年月日に変換する（op: utility_wareki）"},
    #  "処理":["era があれば和暦から西暦へ（from_wareki）","era が無ければ西暦から和暦へ（to_wareki）","年・月・日は整数で検査する"],
    #  "引数":{"req":"西暦から和暦: year・month・day（整数）。和暦から西暦: era・year（整数または「元」）・month・day"},
    #  "戻り値":{"wareki":"和暦の表記（西暦から和暦の時）","year":"西暦の年・month・day（和暦から西暦の時）"},
    #  "副作用":"なし",
    #  "エラー":"不正な日付・元号・範囲外は trainer.InputError"}
    month = _need_int(req, "month")
    day = _need_int(req, "day")
    if "era" in req:
        era = _need_str(req, "era")
        year = req.get("year")
        if year != wareki.GANNEN:
            year = _need_int(req, "year")
        y, m, d = _call(wareki.from_wareki, era, year, month, day)
        return {"year": y, "month": m, "day": d}
    year = _need_int(req, "year")
    return {"wareki": _call(wareki.to_wareki, year, month, day)}


def utility_terms_op(req):
    # {"責務":{"utility_terms_op":"本文の禁止語を推奨語と並べて一覧にする（op: utility_terms）"},
    #  "処理":["text が文字列かを検査する","pairs は辞書の一覧として term_check.find_terms に渡す"],
    #  "引数":{"req":"text（本文）と pairs（[{\"ban\": 禁止語, \"prefer\": 推奨語}] のリスト）"},
    #  "戻り値":{"found":"見つかった位置・禁止語・推奨語の一覧"},
    #  "副作用":"なし。置換はしない",
    #  "エラー":"入力の形が正しくない時は trainer.InputError"}
    text = _need_str(req, "text")
    return {"found": _call(term_check.find_terms, text, req.get("pairs"))}


def utility_redact_op(req):
    # {"責務":{"utility_redact_op":"本文の個人情報（電話・メール・郵便番号）を伏せ字にし、件数を返す（op: utility_redact）"},
    #  "処理":["text が文字列かを検査する","redact.mask で伏せ字にする"],
    #  "引数":{"req":"text（伏せる本文）"},
    #  "戻り値":{"masked":"伏せ字後の本文","count":"伏せた件数"},
    #  "副作用":"なし。外部へ送らない",
    #  "エラー":"text が文字列でない時は trainer.InputError"}
    masked, count = redact.mask(_need_str(req, "text"))
    return {"masked": masked, "count": count}


def utility_diff_op(req):
    # {"責務":{"utility_diff_op":"旧文書と新文書の行の差分を求める（op: utility_diff）"},
    #  "処理":["old と new が文字列かを検査する","doc_diff.diff_lines で行ごとの種類と本文を求める"],
    #  "引数":{"req":"old（旧の文書）と new（新の文書）"},
    #  "戻り値":{"lines":"[{\"kind\": same・add・del, \"text\": 本文}] のリスト"},
    #  "副作用":"なし",
    #  "エラー":"文字列でない時は trainer.InputError"}
    old = _need_str(req, "old")
    new = _need_str(req, "new")
    return {"lines": _call(doc_diff.diff_lines, old, new)}


def utility_exif_op(req):
    # {"責務":{"utility_exif_op":"base64 の JPEG から Exif の位置情報（GPS）を取り除き、base64 で返す（op: utility_exif）"},
    #  "処理":["data_b64 が文字列で上限以内かを検査する","base64 として復号する（不正なら拒否）","exif_strip.strip_gps で位置情報を消し、base64 に戻す"],
    #  "引数":{"req":"data_b64（JPEG のバイト列を base64 にした文字列）"},
    #  "戻り値":{"data_b64":"位置情報を消した JPEG の base64 文字列","size":"バイト数"},
    #  "副作用":"なし。ファイルは書かない",
    #  "エラー":"base64 が不正・JPEG でない・途中で切れた時は trainer.InputError"}
    data_b64 = _need_str(req, "data_b64")
    if len(data_b64) > EXIF_B64_MAX:
        raise trainer.InputError("画像が大きすぎます")
    try:
        data = base64.b64decode(data_b64, validate=True)
    except (binascii.Error, ValueError):
        raise trainer.InputError("data_b64 は base64 の文字列で指定してください")
    out = _call(exif_strip.strip_gps, data)
    return {"data_b64": base64.b64encode(out).decode("ascii"), "size": len(out)}


def _parse_date(text):
    # {"責務":{"_parse_date":"YYYY-MM-DD の文字列を日付にする"},
    #  "処理":["文字列を YYYY-MM-DD として読む","存在しない日付は拒否する"],
    #  "引数":{"text":"日付の文字列"},
    #  "戻り値":"datetime.date",
    #  "副作用":"なし",
    #  "エラー":"形式が違う・存在しない日付は trainer.InputError"}
    try:
        return datetime.date.fromisoformat(text)
    except (TypeError, ValueError):
        raise trainer.InputError(f"日付は YYYY-MM-DD で指定してください: {text!r}")


def utility_timeline_op(req):
    # {"責務":{"utility_timeline_op":"本文から西暦の日付を取り出すか、日付つきの出来事を日付順に並べる（op: utility_timeline）"},
    #  "処理":["events があれば、各日付を検査して timeline.sort_events で昇順にする（同日は出現順）","なければ text から timeline.extract_dates で日付を出現順に取り出し、昇順の一覧も添える"],
    #  "引数":{"req":"events（[{\"date\": \"YYYY-MM-DD\", \"text\": 内容}]）、または text（本文）"},
    #  "戻り値":{"events":"日付の昇順の [{\"date\", \"text\"}]（events の時）","dates":"出現順の日付（YYYY-MM-DD）","sorted":"昇順の日付（text の時）"},
    #  "副作用":"なし",
    #  "エラー":"入力の形や日付の誤りは trainer.InputError"}
    if "events" in req:
        events = req.get("events")
        if not isinstance(events, list):
            raise trainer.InputError("events は一覧で指定してください")
        pairs = []
        for item in events:
            if not isinstance(item, dict):
                raise trainer.InputError("events の各要素はオブジェクトで指定してください")
            pairs.append((_parse_date(item.get("date")), _need_str(item, "text")))
        ordered = timeline.sort_events(pairs)
        return {"events": [{"date": d.isoformat(), "text": t} for d, t in ordered]}
    dates = _call(timeline.extract_dates, _need_str(req, "text"))
    ordered = timeline.sort_events([(d, "") for d in dates])
    return {"dates": [d.isoformat() for d in dates], "sorted": [d.isoformat() for d, _ in ordered]}


def utility_geojson_op(req):
    # {"責務":{"utility_geojson_op":"GeoJSON の文字列を要約する（op: utility_geojson）"},
    #  "処理":["text が文字列かを検査する","geojson_summary.summarize に渡し、その辞書を返す"],
    #  "引数":{"req":"text（GeoJSON の文字列）"},
    #  "戻り値":"種類の件数・範囲・プロパティ名を含む辞書",
    #  "副作用":"なし",
    #  "エラー":"JSON でない・GeoJSON の形でない時は trainer.InputError"}
    return _call(geojson_summary.summarize, _need_str(req, "text"))


def utility_stl_op(req):
    # {"責務":{"utility_stl_op":"ASCII の STL 文字列を要約する（op: utility_stl）"},
    #  "処理":["text が文字列かを検査する","stl_summary.summarize_ascii に渡し、その辞書を返す"],
    #  "引数":{"req":"text（ASCII の STL の文字列）"},
    #  "戻り値":"三角形の数と座標の範囲を含む辞書",
    #  "副作用":"なし",
    #  "エラー":"バイナリや空の入力は trainer.InputError"}
    return _call(stl_summary.summarize_ascii, _need_str(req, "text"))


# 学習の要求の op の登録（名前 → 関数）。serve_main が trainer.OPS に setdefault で足す。
OPS = {
    "utility_unit": utility_unit_op,
    "utility_wareki": utility_wareki_op,
    "utility_terms": utility_terms_op,
    "utility_redact": utility_redact_op,
    "utility_diff": utility_diff_op,
    "utility_exif": utility_exif_op,
    "utility_timeline": utility_timeline_op,
    "utility_geojson": utility_geojson_op,
    "utility_stl": utility_stl_op,
}
