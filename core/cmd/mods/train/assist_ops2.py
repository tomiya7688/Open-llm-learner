# 補助機能の第八陣（U3301・U3304・U3305）の純粋な関数を、学習の要求の op として呼べるようにする入口。
# {"責務":{"module":"買い物・単語帳・締め切り・目次・読みやすさ・表の検査・長文の分割・JSONL 検査・説明文・損失の傾き・反復の間隔・プリセットの案内・文献の検索と書式・検査番号を、要求の辞書から呼べる op にまとめる。学習の状態や資源には触れない",
#  "処理":["要求の型と範囲を検査する","部品の関数に渡し、結果を JSON にできる dict で返す","部品の ValueError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"各 op の要求の辞書（op ごとの形は各 *_op の説明を参照）"},
#  "戻り値":{"各 op":"結果の dict（各 op の戻り値の説明を参照）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import math

import barcode_read
import barcode_scan
import biblio_format
import biblio_search
import caption_timing
import choreo_steps
import chunking
import code_check
import crossref_query
import crossref_to_bibtex
import deadline_days
import flashcards
import interp_pipeline
import jsonl_check
import loss_trend
import markdown_table_check
import markdown_toc
import model_card
import moe_gguf_plan
import musicxml_read
import musicxml_to_abc
import preset_guide
import readability
import score_transpose
import shopping_list
import spaced_review
import trainer

# 資源の区分の境目（GB）。RAM は 16・32、VRAM は 8・16 を境にする（これ未満は小、未満は中、それ以上は大）
RAM_BORDERS = (16, 32)
VRAM_BORDERS = (8, 16)


# {"責務":{"_need_str":"要求の項目が文字列かを検査する"},
#  "処理":["項目の値が str かを確かめる"],
#  "引数":{"req":"要求の辞書","key":"項目の名前"},
#  "戻り値":"検査を通った文字列",
#  "副作用":"なし",
#  "エラー":"文字列でない時は trainer.InputError"}
def _need_str(req, key):
    value = req.get(key)
    if not isinstance(value, str):
        raise trainer.InputError(f"{key} は文字列で指定してください")
    return value


# {"責務":{"_need_list":"要求の項目が列（list）かを検査する"},
#  "処理":["項目の値が list かを確かめる"],
#  "引数":{"req":"要求の辞書","key":"項目の名前"},
#  "戻り値":"検査を通った list",
#  "副作用":"なし",
#  "エラー":"list でない時は trainer.InputError"}
def _need_list(req, key):
    value = req.get(key)
    if not isinstance(value, list):
        raise trainer.InputError(f"{key} は列で指定してください")
    return value


# {"責務":{"_need_str_list":"要求の項目が、文字列だけの列かを検査する"},
#  "処理":["list であることを確かめる","各要素が str であることを確かめる"],
#  "引数":{"req":"要求の辞書","key":"項目の名前"},
#  "戻り値":"検査を通った文字列の list",
#  "副作用":"なし",
#  "エラー":"list でない、または文字列でない要素があれば trainer.InputError"}
def _need_str_list(req, key):
    value = _need_list(req, key)
    if not all(isinstance(x, str) for x in value):
        raise trainer.InputError(f"{key} は文字列の列で指定してください")
    return value


# {"責務":{"_need_dict":"要求の項目が辞書（dict）かを検査する"},
#  "処理":["項目の値が dict かを確かめる"],
#  "引数":{"req":"要求の辞書","key":"項目の名前"},
#  "戻り値":"検査を通った dict",
#  "副作用":"なし",
#  "エラー":"dict でない時は trainer.InputError"}
def _need_dict(req, key):
    value = req.get(key)
    if not isinstance(value, dict):
        raise trainer.InputError(f"{key} は辞書で指定してください")
    return value


# {"責務":{"_need_number":"要求の項目が数（真偽値を除く）かを検査する"},
#  "処理":["項目の値が int か float で、bool でないかを確かめる"],
#  "引数":{"req":"要求の辞書","key":"項目の名前"},
#  "戻り値":"検査を通った数",
#  "副作用":"なし",
#  "エラー":"数でない時は trainer.InputError"}
def _need_number(req, key):
    value = req.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise trainer.InputError(f"{key} は数で指定してください")
    return value


# {"責務":{"_need_int":"要求の項目が整数（真偽値を除く）かを検査する"},
#  "処理":["項目の値が int で、bool でないかを確かめる"],
#  "引数":{"req":"要求の辞書","key":"項目の名前"},
#  "戻り値":"検査を通った整数",
#  "副作用":"なし",
#  "エラー":"整数でない時は trainer.InputError"}
def _need_int(req, key):
    value = req.get(key)
    if isinstance(value, bool) or not isinstance(value, int):
        raise trainer.InputError(f"{key} は整数で指定してください")
    return value


# {"責務":{"_need_bool":"要求の項目が真偽値かを検査する"},
#  "処理":["項目の値が bool かを確かめる"],
#  "引数":{"req":"要求の辞書","key":"項目の名前"},
#  "戻り値":"検査を通った真偽値",
#  "副作用":"なし",
#  "エラー":"真偽値でない時は trainer.InputError"}
def _need_bool(req, key):
    value = req.get(key)
    if not isinstance(value, bool):
        raise trainer.InputError(f"{key} は真偽値で指定してください")
    return value


# {"責務":{"_call":"部品の関数を呼び、ValueError を trainer.InputError に言い換える"},
#  "処理":["関数を引数つきで呼ぶ","ValueError は同じ文言の trainer.InputError にして送出する"],
#  "引数":{"func":"呼ぶ部品の関数","args":"関数に渡す引数"},
#  "戻り値":"関数の戻り値",
#  "副作用":"部品の副作用に従う（この関数自身は何もしない）",
#  "エラー":"ValueError を trainer.InputError に言い換える"}
def _call(func, *args):
    try:
        return func(*args)
    except trainer.InputError:
        raise
    except ValueError as exc:
        raise trainer.InputError(str(exc))


# {"責務":{"_tier":"数の値を、境目に沿って 小・中・大 のどれかにする"},
#  "処理":["境目の小さい方より小さければ 小","次の境目より小さければ 中","それ以外は 大"],
#  "引数":{"value":"GB の数（0 以上の有限の数）","borders":"境目の二つの組（小さい順）"},
#  "戻り値":"資源の区分の文字列（小・中・大）",
#  "副作用":"なし",
#  "エラー":"なし"}
def _tier(value, borders):
    if value < borders[0]:
        return "小"
    if value < borders[1]:
        return "中"
    return "大"


# {"責務":{"_resource_level":"RAM と VRAM の GB から、suggest_preset に渡す資源の区分を決める"},
#  "処理":["RAM と VRAM をそれぞれ区分にする","低い方の区分を返す（片方が足りない時に重い既定を選ばないため）"],
#  "引数":{"ram_gb":"RAM の GB（0 以上）","vram_gb":"VRAM の GB（0 以上）"},
#  "戻り値":"資源の区分（小・中・大）",
#  "副作用":"なし",
#  "エラー":"なし"}
def _resource_level(ram_gb, vram_gb):
    ram_tier = _tier(ram_gb, RAM_BORDERS)
    vram_tier = _tier(vram_gb, VRAM_BORDERS)
    return min(ram_tier, vram_tier, key=preset_guide.RESOURCE_LEVELS.index)


# {"責務":{"utility_shopping_op":"複数のレシピの材料を、名前と単位ごとに合計した買い物リストにする（op: utility_shopping）"},
#  "処理":["recipes が列かを検査する","shopping_list.aggregate_shopping に渡す"],
#  "引数":{"req":"recipes（レシピの列。各レシピは name・amount・unit を持つ材料の列）"},
#  "戻り値":{"items":"[{name, amount, unit}] の列（名前の昇順）"},
#  "副作用":"なし",
#  "エラー":"列でない・材料の形や分量の誤りは trainer.InputError"}
def utility_shopping_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    recipes = _need_list(req, "recipes")
    return {"items": _call(shopping_list.aggregate_shopping, recipes)}


# {"責務":{"utility_flashcards_parse_op":"単語帳の CSV の文字列から、カードと不備の行を取り出す（op: utility_flashcards_parse）"},
#  "処理":["text が文字列かを検査する","flashcards.parse_flashcards_csv に渡す"],
#  "引数":{"req":"text（CSV の文字列。1 行目は見出し）"},
#  "戻り値":{"cards":"[{front, back, note}] の列","problems":"[{line, reason}] の列"},
#  "副作用":"なし",
#  "エラー":"文字列でない・見出しが無い時は trainer.InputError"}
def utility_flashcards_parse_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    text = _need_str(req, "text")
    return _call(flashcards.parse_flashcards_csv, text)


# {"責務":{"utility_flashcards_write_op":"単語帳のカードを、見出し付きの CSV の文字列にする（op: utility_flashcards_write）"},
#  "処理":["cards が列かを検査する","flashcards.write_flashcards_csv に渡す"],
#  "引数":{"req":"cards（[{front, back, note}] の列。note は省略可）"},
#  "戻り値":{"csv_text":"見出し付きの CSV の文字列（改行は LF）"},
#  "副作用":"なし",
#  "エラー":"列でない・カードの形が違う時は trainer.InputError"}
def utility_flashcards_write_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    cards = _need_list(req, "cards")
    return {"csv_text": _call(flashcards.write_flashcards_csv, cards)}


# {"責務":{"utility_deadline_op":"今日から締め切りまでの暦日数と営業日数を数える（op: utility_deadline）"},
#  "処理":["today・deadline が文字列かを検査する","holidays が列かを検査する","deadline_days.deadline_counts に渡す"],
#  "引数":{"req":"today・deadline（YYYY-MM-DD の文字列）と holidays（YYYY-MM-DD の列）"},
#  "戻り値":{"counts":"{calendar_days, business_days}。締め切りが前なら両方負"},
#  "副作用":"なし",
#  "エラー":"日付の形の誤り・存在しない日付・列でない時は trainer.InputError"}
def utility_deadline_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    today = _need_str(req, "today")
    deadline = _need_str(req, "deadline")
    holidays = _need_list(req, "holidays")
    return {"counts": _call(deadline_days.deadline_counts, today, deadline, holidays)}


# {"責務":{"utility_toc_op":"Markdown の見出しから目次の一覧と目次の Markdown 文字列を作る（op: utility_toc）"},
#  "処理":["markdown が文字列かを検査する","markdown_toc.build_toc に渡し、組の戻り値を二つの項目にする"],
#  "引数":{"req":"markdown（Markdown の文字列）"},
#  "戻り値":{"entries":"[{level, title, anchor}] の列","toc":"目次の Markdown 文字列"},
#  "副作用":"なし",
#  "エラー":"文字列でない時は trainer.InputError"}
def utility_toc_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    markdown = _need_str(req, "markdown")
    entries, toc = _call(markdown_toc.build_toc, markdown)
    return {"entries": entries, "toc": toc}


# {"責務":{"utility_readability_op":"文章から文の数・平均と最長の字数・漢字とカタカナの割合を数える（op: utility_readability）"},
#  "処理":["text が文字列かを検査する","readability.readability_stats に渡す"],
#  "引数":{"req":"text（文章の文字列）"},
#  "戻り値":"指標の辞書（sentences・avg_chars・max_chars・kanji_ratio・katakana_ratio）",
#  "副作用":"なし",
#  "エラー":"文字列でない時は trainer.InputError"}
def utility_readability_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    text = _need_str(req, "text")
    return _call(readability.readability_stats, text)


# {"責務":{"utility_table_check_op":"Markdown の表の列数の食い違いを見つける（op: utility_table_check）"},
#  "処理":["markdown が文字列かを検査する","markdown_table_check.check_markdown_tables に渡す"],
#  "引数":{"req":"markdown（Markdown の文字列）"},
#  "戻り値":{"problems":"[{line, expected, actual}] の列（line は 1 始まり）"},
#  "副作用":"なし",
#  "エラー":"文字列でない時は trainer.InputError"}
def utility_table_check_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    markdown = _need_str(req, "markdown")
    return {"problems": _call(markdown_table_check.check_markdown_tables, markdown)}


# {"責務":{"utility_chunks_op":"長文を文の境界で区切り、上限以下の区間にして、重ねの字数ぶん隣と重ねる（op: utility_chunks）"},
#  "処理":["text が文字列、max_chars と overlap が整数かを検査する","chunking.split_chunks に渡す"],
#  "引数":{"req":"text（文字列）、max_chars（1 以上の整数）、overlap（0 以上で max_chars 未満の整数）"},
#  "戻り値":{"chunks":"区間の列（文字列の列）"},
#  "副作用":"なし",
#  "エラー":"型や範囲の誤りは trainer.InputError"}
def utility_chunks_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    text = _need_str(req, "text")
    max_chars = _need_int(req, "max_chars")
    overlap = _need_int(req, "overlap")
    return {"chunks": _call(chunking.split_chunks, text, max_chars, overlap)}


# {"責務":{"utility_jsonl_op":"JSONL の各行が JSON オブジェクトで、必須キーの値が文字列かつ上限以内かを確かめる（op: utility_jsonl）"},
#  "処理":["text と required_keys（文字列の列）と max_chars（整数）を検査する","jsonl_check.check_jsonl に渡す"],
#  "引数":{"req":"text（JSONL の文字列）、required_keys（必須キーの文字列の列）、max_chars（値の文字数の上限、1 以上の整数）"},
#  "戻り値":{"ok_lines":"正しい行数","problems":"[{line, reason}] の列"},
#  "副作用":"なし",
#  "エラー":"型や範囲の誤りは trainer.InputError"}
def utility_jsonl_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    text = _need_str(req, "text")
    required_keys = _need_str_list(req, "required_keys")
    max_chars = _need_int(req, "max_chars")
    return _call(jsonl_check.check_jsonl, text, required_keys, max_chars)


# {"責務":{"utility_model_card_op":"学習の設定と評価結果から、配布用の Markdown の説明文を作る（op: utility_model_card）"},
#  "処理":["config と metrics が辞書かを検査する","model_card.build_model_card に渡し、markdown の項目にする"],
#  "引数":{"req":"config（学習の設定の辞書。name は必須）と metrics（評価結果の辞書。値は数）"},
#  "戻り値":{"markdown":"説明文の Markdown（末尾は改行 1 つ）"},
#  "副作用":"なし",
#  "エラー":"辞書でない・name が無い・値が数でない時は trainer.InputError"}
def utility_model_card_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    config = _need_dict(req, "config")
    metrics = _need_dict(req, "metrics")
    return {"markdown": _call(model_card.build_model_card, config, metrics)}


# {"責務":{"utility_loss_trend_op":"損失の列の直近の平均と前の平均を比べ、傾向の判定と傾きを返す（op: utility_loss_trend）"},
#  "処理":["losses が列、window が整数、flat_ratio が数かを検査する","loss_trend.judge_loss_trend に渡す"],
#  "引数":{"req":"losses（数の列）、window（平均を取る個数、1 以上の整数）、flat_ratio（止まったとみなす相対的な変化の上限、0 より大きい数）"},
#  "戻り値":{"verdict":"判定の文字列","recent_mean":"直近の平均","slope":"傾き"},
#  "副作用":"なし",
#  "エラー":"型や範囲の誤りは trainer.InputError"}
def utility_loss_trend_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    losses = _need_list(req, "losses")
    window = _need_int(req, "window")
    flat_ratio = _need_number(req, "flat_ratio")
    return _call(loss_trend.judge_loss_trend, losses, window, flat_ratio)


# {"責務":{"utility_spaced_op":"直前の間隔・正答・連続正答数から、次の復習の間隔と新しい連続正答数を返す（op: utility_spaced）"},
#  "処理":["prev_interval と streak が整数、correct が真偽値かを検査する","spaced_review.next_review に渡す"],
#  "引数":{"req":"prev_interval（直前の間隔の日数、初回は 0）、correct（正答なら true）、streak（今日までの連続正答数）"},
#  "戻り値":{"interval_days":"次の間隔（整数）","streak":"新しい連続正答数（整数）"},
#  "副作用":"なし",
#  "エラー":"型や範囲の誤りは trainer.InputError"}
def utility_spaced_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    prev_interval = _need_int(req, "prev_interval")
    correct = _need_bool(req, "correct")
    streak = _need_int(req, "streak")
    return _call(spaced_review.next_review, prev_interval, correct, streak)


# {"責務":{"utility_preset_op":"用途の文と RAM・VRAM の GB から、おすすめのプリセットの名前と理由を返す（op: utility_preset）"},
#  "処理":["use が文字列、ram_gb と vram_gb が 0 以上の有限の数かを検査する","RAM と VRAM を資源の区分にし、低い方を使う","preset_guide.suggest_preset に渡す"],
#  "引数":{"req":"use（利用者の用途の文字列）、ram_gb（RAM の GB）、vram_gb（VRAM の GB）"},
#  "戻り値":{"preset":"presets.py の項目の名前","reason":"選んだ理由の一文"},
#  "副作用":"なし",
#  "エラー":"型や範囲の誤り、用途が空の時は trainer.InputError"}
def utility_preset_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    use = _need_str(req, "use")
    ram_gb = _need_number(req, "ram_gb")
    vram_gb = _need_number(req, "vram_gb")
    if not (math.isfinite(ram_gb) and math.isfinite(vram_gb)) or ram_gb < 0 or vram_gb < 0:
        raise trainer.InputError("ram_gb と vram_gb は 0 以上の有限の数で指定してください")
    resource = _resource_level(ram_gb, vram_gb)
    return _call(preset_guide.suggest_preset, resource, use)


# {"責務":{"utility_biblio_search_op":"BibTeX または CSV の文字列から、検索語を欄の値に含む文献を返す（op: utility_biblio_search）"},
#  "処理":["text・query・field が文字列かを検査する","biblio_search.search_biblio に渡す"],
#  "引数":{"req":"text（BibTeX または CSV の全文）、query（検索語）、field（title・author・year のどれか）"},
#  "戻り値":{"items":"一致した文献の列 [{key, title, author, year}]（無ければ空の列）"},
#  "副作用":"なし",
#  "エラー":"文字列でない・検索語が空・欄の名前の誤りは trainer.InputError"}
def utility_biblio_search_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    text = _need_str(req, "text")
    query = _need_str(req, "query")
    field = _need_str(req, "field")
    return {"items": _call(biblio_search.search_biblio, text, query, field)}


# {"責務":{"utility_biblio_format_op":"文献の項目から、「著者（年）．題名．掲載先．」の一行の参考文献を作る（op: utility_biblio_format）"},
#  "処理":["item が辞書かを検査する","biblio_format.format_reference に渡し、reference の項目にする"],
#  "引数":{"req":"item（{title, authors（文字列の列）, year（4 桁の数）, venue（省略可）} の辞書）"},
#  "戻り値":{"reference":"参考文献の一行"},
#  "副作用":"なし",
#  "エラー":"辞書でない・題名や年の誤りは trainer.InputError"}
def utility_biblio_format_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    item = _need_dict(req, "item")
    return {"reference": _call(biblio_format.format_reference, item)}


# {"責務":{"utility_code_check_op":"EAN-13 または ISBN-13 の番号の桁数と検査番号を確かめる（op: utility_code_check）"},
#  "処理":["text が文字列かを検査する","code_check.check_code に渡す"],
#  "引数":{"req":"text（番号の文字列。ハイフンと空白を含んでよい）"},
#  "戻り値":{"digits":"数字 13 桁の文字列","kind":"EAN-13 か ISBN-13","valid":"検査番号が合えば true"},
#  "副作用":"なし",
#  "エラー":"文字列でない・数字でない・13 桁でない時は trainer.InputError"}
def utility_code_check_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    text = _need_str(req, "text")
    return _call(code_check.check_code, text)


# {"責務":{"utility_barcode_op":"一行ぶんの 0/1 の列から EAN-13 の数字を読み取る（op: utility_barcode）"},
#  "処理":["bits が列かを検査する","barcode_read.read_ean13 に渡し、結果の辞書をそのまま返す"],
#  "引数":{"req":"bits（0 と 1 の整数の列。最低 95 要素）"},
#  "戻り値":{"ok":"読めたら true、読めなければ false","code":"読めた時の 13 桁の文字列","reason":"読めなかった理由（ok が false の時）"},
#  "副作用":"なし",
#  "エラー":"列でない・0/1 でない要素・長さ不足は trainer.InputError。検査数字の不一致は ok を false にして返す"}
def utility_barcode_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    bits = _need_list(req, "bits")
    return _call(barcode_read.read_ean13, bits)


# {"責務":{"utility_transpose_op":"ABC 記法の文字列を指定の半音数だけ移調し、音符の一覧と移調後の ABC を返す（op: utility_transpose）"},
#  "処理":["text が文字列、semitones が整数かを検査する","score_transpose.transpose_abc に渡し、結果の辞書をそのまま返す"],
#  "引数":{"req":"text（ABC 記法の文字列）、semitones（移調の半音数。-24 から 24 の整数）"},
#  "戻り値":{"notes":"[{pitch, octave, midi}] の列","abc":"移調後の ABC の文字列"},
#  "副作用":"なし",
#  "エラー":"型の誤りや範囲外・未対応の音名は trainer.InputError"}
def utility_transpose_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    text = _need_str(req, "text")
    semitones = _need_int(req, "semitones")
    return _call(score_transpose.transpose_abc, text, semitones)


# {"責務":{"utility_captions_op":"訳文の文の列を、総時間と一行の最大文字数に合わせて字幕の行の時間割りにする（op: utility_captions）"},
#  "処理":["sentences が文字列の列、total_seconds が数、max_chars が整数かを検査する","caption_timing.plan_captions に渡し、結果を captions の項目にする"],
#  "引数":{"req":"sentences（文字列の列）、total_seconds（総時間の秒。0 より大きい有限の数）、max_chars（一行の最大文字数。1 以上の整数）"},
#  "戻り値":{"captions":"[{start, end, text}] の列（start・end は秒）"},
#  "副作用":"なし",
#  "エラー":"型や範囲の誤りは trainer.InputError"}
def utility_captions_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    sentences = _need_str_list(req, "sentences")
    total_seconds = _need_number(req, "total_seconds")
    max_chars = _need_int(req, "max_chars")
    return {"captions": _call(caption_timing.plan_captions, sentences, total_seconds, max_chars)}


# {"責務":{"_call_checked":"部品の関数を呼び、ValueError と TypeError を trainer.InputError に言い換える"},
#  "処理":["関数を引数つきで呼ぶ","ValueError・TypeError は同じ文言の trainer.InputError にして送出する"],
#  "引数":{"func":"呼ぶ部品の関数","args":"関数に渡す引数"},
#  "戻り値":"関数の戻り値",
#  "副作用":"部品の副作用に従う（この関数自身は何もしない）",
#  "エラー":"ValueError・TypeError を trainer.InputError に言い換える"}
def _call_checked(func, *args):
    try:
        return func(*args)
    except trainer.InputError:
        raise
    except (ValueError, TypeError) as exc:
        raise trainer.InputError(str(exc))


# {"責務":{"_pass_through":"入力をそのまま返す段（名前だけの段の実行に使う）"},
#  "処理":["入力を変えずに返す"],
#  "引数":{"x":"区間の入力"},
#  "戻り値":"入力と同じ値",
#  "副作用":"なし",
#  "エラー":"なし"}
def _pass_through(x):
    return x


# {"責務":{"utility_musicxml_read_op":"MusicXML の文字列から音符と休符の列を読む（op: utility_musicxml_read）"},
#  "処理":["xml_text が文字列かを検査する","musicxml_read.read_notes に渡し、notes の項目にする"],
#  "引数":{"req":"xml_text（MusicXML の文字列）"},
#  "戻り値":{"notes":"[{step, alter, octave, duration, rest}] の列"},
#  "副作用":"なし",
#  "エラー":"型の誤りや不正な MusicXML は trainer.InputError"}
def utility_musicxml_read_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    xml_text = _need_str(req, "xml_text")
    return {"notes": _call_checked(musicxml_read.read_notes, xml_text)}


# {"責務":{"utility_crossref_query_op":"書誌の題名と著者から検索の問い合わせ文字列を作り、json_text があれば応答を項目の列にする（op: utility_crossref_query）"},
#  "処理":["title が文字列、author が文字列（省略は空）、rows が整数かを検査する","crossref_query.build_query で問い合わせ文字列を作る","json_text があれば crossref_query.parse_response で項目の列を作る"],
#  "引数":{"req":"title（題名）、author（著者名、省略可）、rows（取得件数。1 から 100）、json_text（Crossref の応答の文字列、省略可）"},
#  "戻り値":{"query":"問い合わせ文字列","items":"json_text がある時だけ、項目 {title, authors, year, doi} の列"},
#  "副作用":"なし（通信はしない）",
#  "エラー":"型や範囲の誤りは trainer.InputError"}
def utility_crossref_query_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    title = _need_str(req, "title")
    author = req.get("author", "")
    if not isinstance(author, str):
        raise trainer.InputError("author は文字列で指定してください")
    rows = _need_int(req, "rows")
    result = {"query": _call_checked(crossref_query.build_query, title, author, rows)}
    if "json_text" in req:
        json_text = _need_str(req, "json_text")
        result["items"] = _call_checked(crossref_query.parse_response, json_text)
    return result


# {"責務":{"utility_barcode_scan_op":"輝度の二次元配列から EAN-13 の行を探す（op: utility_barcode_scan）"},
#  "処理":["gray が列かを検査する","barcode_scan.scan_rows に渡し、結果の辞書をそのまま返す"],
#  "引数":{"req":"gray（行の列。各要素は 0 から 255 の整数の列）"},
#  "戻り値":{"ok":"成功なら true（row・bits・code を持つ）、失敗なら false（reason を持つ）"},
#  "副作用":"なし",
#  "エラー":"形や値が不正な時は trainer.InputError。読めないことは ok を false にして返す"}
def utility_barcode_scan_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    gray = _need_list(req, "gray")
    return _call_checked(barcode_scan.scan_rows, gray)


# {"責務":{"utility_moe_gguf_plan_op":"MoE の書き出し計画の名前と形を検査し、問題の一覧を返す（op: utility_moe_gguf_plan）"},
#  "処理":["plan が辞書かを検査する","moe_gguf_plan.check_plan に渡し、問題の一覧を problems の項目にする"],
#  "引数":{"req":"plan（n_layer・expert_count・tensors を持つ辞書）"},
#  "戻り値":{"problems":"問題を説明する文字列の列（問題が無ければ空）"},
#  "副作用":"なし（書き出しはしない）",
#  "エラー":"型や範囲の誤りは trainer.InputError"}
def utility_moe_gguf_plan_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    plan = _need_dict(req, "plan")
    return {"problems": _call_checked(moe_gguf_plan.check_plan, plan)}


# {"責務":{"utility_interp_pipeline_op":"段の名前の列に区間の列を順に流し、区間ごとの結果・失敗・段ごとの時間と件数を返す（op: utility_interp_pipeline）"},
#  "処理":["stages（段の名前の列）と segments（区間の文字列の列）を検査する","各段名に、入力をそのまま返す段（_pass_through）を組む","interp_pipeline.run_pipeline に渡し、結果の辞書をそのまま返す"],
#  "引数":{"req":"stages（段の名前の列。空でない文字列）、segments（区間の文字列の列）"},
#  "戻り値":{"dict":"results（区間ごとの出力）、errors（区間ごとの失敗）、stats（段ごとの name・seconds・count）"},
#  "副作用":"なし（外部の認識・翻訳・音声の実装は持たず、段は入力を返すだけ）",
#  "エラー":"型や形の誤りは trainer.InputError"}
def utility_interp_pipeline_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    names = _need_str_list(req, "stages")
    segments = _need_str_list(req, "segments")
    stages = [(name, _pass_through) for name in names]
    return _call_checked(interp_pipeline.run_pipeline, stages, segments)


# {"責務":{"utility_choreo_steps_op":"空白区切りの振付の語を、拍とステップ名に分ける（op: utility_choreo_steps）"},
#  "処理":["text が文字列かを検査する","choreo_steps.parse_steps に渡し、結果の辞書をそのまま返す"],
#  "引数":{"req":"text（数字とステップ名を空白で区切った文字列）"},
#  "戻り値":{"beats":"拍の合計","steps":"ステップ名の列","items":"{type, value} の列"},
#  "副作用":"なし",
#  "エラー":"型の誤りや未知の語は trainer.InputError"}
def utility_choreo_steps_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    text = _need_str(req, "text")
    return _call_checked(choreo_steps.parse_steps, text)


# {"責務":{"utility_musicxml_to_abc_op":"MusicXML の音符の列を ABC 記法の文字列にする（op: utility_musicxml_to_abc）"},
#  "処理":["notes が列かを検査する","musicxml_to_abc.to_abc に渡し、abc の項目にする"],
#  "引数":{"req":"notes（musicxml_read の音符の辞書の列）"},
#  "戻り値":{"abc":"ABC 記法の文字列"},
#  "副作用":"なし",
#  "エラー":"型の誤りや不正な音符は trainer.InputError"}
def utility_musicxml_to_abc_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    notes = _need_list(req, "notes")
    return {"abc": _call_checked(musicxml_to_abc.to_abc, notes)}


# {"責務":{"utility_crossref_to_bibtex_op":"書誌の項目を BibTeX の一件の文字列にする（op: utility_crossref_to_bibtex）"},
#  "処理":["item が辞書かを検査する","crossref_to_bibtex.to_bibtex に渡し、bibtex の項目にする"],
#  "引数":{"req":"item（title・authors・year・doi を持つ辞書）"},
#  "戻り値":{"bibtex":"@article{鍵, ...} の文字列"},
#  "副作用":"なし",
#  "エラー":"型や値の誤りは trainer.InputError"}
def utility_crossref_to_bibtex_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    item = _need_dict(req, "item")
    return {"bibtex": _call_checked(crossref_to_bibtex.to_bibtex, item)}


# 補助機能の第八陣の op の登録（名前 → 関数）。serve_main が trainer.OPS に setdefault で足す。
OPS = {
    "utility_shopping": utility_shopping_op,
    "utility_flashcards_parse": utility_flashcards_parse_op,
    "utility_flashcards_write": utility_flashcards_write_op,
    "utility_deadline": utility_deadline_op,
    "utility_toc": utility_toc_op,
    "utility_readability": utility_readability_op,
    "utility_table_check": utility_table_check_op,
    "utility_chunks": utility_chunks_op,
    "utility_jsonl": utility_jsonl_op,
    "utility_model_card": utility_model_card_op,
    "utility_loss_trend": utility_loss_trend_op,
    "utility_spaced": utility_spaced_op,
    "utility_preset": utility_preset_op,
    "utility_biblio_search": utility_biblio_search_op,
    "utility_biblio_format": utility_biblio_format_op,
    "utility_code_check": utility_code_check_op,
    "utility_barcode": utility_barcode_op,
    "utility_transpose": utility_transpose_op,
    "utility_captions": utility_captions_op,
    "utility_musicxml_read": utility_musicxml_read_op,
    "utility_crossref_query": utility_crossref_query_op,
    "utility_barcode_scan": utility_barcode_scan_op,
    "utility_moe_gguf_plan": utility_moe_gguf_plan_op,
    "utility_interp_pipeline": utility_interp_pipeline_op,
    "utility_choreo_steps": utility_choreo_steps_op,
    "utility_musicxml_to_abc": utility_musicxml_to_abc_op,
    "utility_crossref_to_bibtex": utility_crossref_to_bibtex_op,
}
