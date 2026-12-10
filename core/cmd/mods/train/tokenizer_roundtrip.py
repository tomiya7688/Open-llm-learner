# トークナイザの往復検査。データの各行を符号化して復号し、元の文字列に戻るかを確かめる。戻らない行を報告し、学習前に tokenizer の抜けを見つける。
# {"責務":{"module":"tokenizer.json を読み、データの先頭から非空の行を符号化・復号して、元に戻らない行（符号化できない行を含む）を数えて報告する"},
#  "処理":["入力の検査（model_dir・dataset・max_lines・max_mismatches_reported）","tokenizer.json を読む","データを UTF-8 で読み、非空の行を max_lines 行まで取る","各行を符号化して復号し、元と比べる","不一致の行を先頭から報告用に残し、総数と合否を返す"],
#  "引数":{"req":"model_dir（tokenizer.json のあるフォルダ・必須）・dataset（UTF-8 のテキストファイル・必須）・max_lines（1 から 10000・既定 1000）・max_mismatches_reported（1 から 50・既定 10）"},
#  "戻り値":{"lines_checked":"検査した非空の行数","mismatches":"元に戻らなかった行の総数","ok":"不一致が 0 件なら true","examples":"先頭の不一致の行（行番号・text・back、各 80 文字まで）"},
#  "副作用":{"ファイル":"読み取りのみ"},
#  "エラー":"入力が不正・tokenizer.json が無い・データが無い時は trainer.InputError"}
import os

import hf_tokenizer
import trainer

# 既定の値と範囲。
DEFAULT_MAX_LINES = 1000
MAX_LINES_RANGE = (1, 10000)
DEFAULT_MAX_REPORTED = 10
MAX_REPORTED_RANGE = (1, 50)
# 報告に載せる文字数の上限。
TEXT_LIMIT = 80


def _check_int(value, name, low, high, default):
    # {"責務":{"_check_int":"整数の入力を検査し、省略時は既定値を返す"},
    #  "処理":["None なら既定値を返す","bool を拒否する（True は 1 とみなさない）","整数で範囲内か確かめる"],
    #  "引数":{"value":"利用者の値","name":"エラーに出す項目名","low":"下限（含む）","high":"上限（含む）","default":"省略時の既定値"},
    #  "戻り値":"検査済みの整数",
    #  "エラー":"整数でない・bool・範囲外は trainer.InputError"}
    if value is None:
        return default
    if isinstance(value, bool) or not isinstance(value, int):
        raise trainer.InputError(f"{name} は整数で指定してください")
    if not (low <= value <= high):
        raise trainer.InputError(f"{name} は {low} から {high} の範囲で指定してください")
    return value


def _check_inputs(req):
    # {"責務":{"_check_inputs":"要求の項目を検査し、検査済みの値を返す"},
    #  "処理":["model_dir が既存のフォルダで tokenizer.json を持つか確かめる","dataset が既存のファイルか確かめる","max_lines と max_mismatches_reported を範囲で検査する"],
    #  "引数":{"req":"検査する要求の辞書"},
    #  "戻り値":{"model_dir":"フォルダの場所","dataset":"データの場所","max_lines":"行数の上限","max_reported":"報告する不一致の上限"},
    #  "エラー":"不正な入力は trainer.InputError"}
    model_dir = req.get("model_dir")
    if not isinstance(model_dir, str) or not model_dir:
        raise trainer.InputError("model_dir を指定してください")
    if not os.path.isdir(model_dir):
        raise trainer.InputError("model_dir がフォルダではありません")
    if not os.path.isfile(os.path.join(model_dir, "tokenizer.json")):
        raise trainer.InputError("model_dir に tokenizer.json がありません")
    dataset = req.get("dataset")
    if not isinstance(dataset, str) or not dataset:
        raise trainer.InputError("dataset を指定してください")
    if not os.path.isfile(dataset):
        raise trainer.InputError("dataset が見つかりません")
    max_lines = _check_int(req.get("max_lines"), "max_lines", MAX_LINES_RANGE[0], MAX_LINES_RANGE[1],
                           DEFAULT_MAX_LINES)
    max_reported = _check_int(req.get("max_mismatches_reported"), "max_mismatches_reported",
                              MAX_REPORTED_RANGE[0], MAX_REPORTED_RANGE[1], DEFAULT_MAX_REPORTED)
    return {"model_dir": model_dir, "dataset": dataset, "max_lines": max_lines, "max_reported": max_reported}


def _nonempty_lines(path, limit):
    # {"責務":{"_nonempty_lines":"UTF-8 のファイルから、空でない行を先頭から limit 行まで（行番号付きで）取る"},
    #  "処理":["ファイルを UTF-8 で一行ずつ読む","末尾の改行だけを外す","空白だけの行は飛ばす","limit 行に達したら止める"],
    #  "引数":{"path":"データファイルの場所","limit":"取る行数の上限"},
    #  "戻り値":"(行番号, 行の文字列) の列（行番号は 1 始まりの物理行番号）",
    #  "副作用":"読み取りのみ",
    #  "エラー":"UTF-8 として読めない時は UnicodeDecodeError（呼び出し側で扱わない）"}
    out = []
    with open(path, encoding="utf-8") as f:
        for number, raw in enumerate(f, start=1):
            line = raw.rstrip("\r\n")  # 末尾の改行（CRLF を含む）だけを外す
            if not line.strip():
                continue
            out.append((number, line))
            if len(out) >= limit:
                break
    return out


def _encode_decode(tok, line):
    # {"責務":{"_encode_decode":"一行を符号化して復号し、戻った文字列を返す。語彙に無い文字で符号化できない時は None を返す"},
    #  "処理":["encode で ID の列にする","decode で文字列に戻す","語彙に無い文字で InputError が出た時は None とする（tokenizer の抜け）"],
    #  "引数":{"tok":"HFTokenizer","line":"検査する一行"},
    #  "戻り値":"復号した文字列、符号化できない時は None",
    #  "エラー":"符号化の InputError は None に変えて返す。それ以外は上へ伝える"}
    try:
        ids = tok.encode(line)
    except trainer.InputError:
        return None
    return tok.decode(ids)


def check_roundtrip(req):
    # {"責務":{"check_roundtrip":"データの非空の行を符号化・復号し、元に戻らない行を数えて報告する"},
    #  "処理":["入力を検査する","tokenizer.json を読む","非空の行を max_lines 行まで取る","行ごとに符号化・復号して元と比べ、不一致を数えて先頭から報告用に残す"],
    #  "引数":{"req":"model_dir・dataset・max_lines（省略可）・max_mismatches_reported（省略可）"},
    #  "戻り値":{"lines_checked":"検査した行数","mismatches":"不一致の総数","ok":"不一致が 0 件なら true","examples":"先頭の不一致（line・text・back、各 80 文字まで）"},
    #  "副作用":"読み取りのみ",
    #  "エラー":"入力の誤りは trainer.InputError"}
    checked = _check_inputs(req)
    tok = hf_tokenizer.load(os.path.join(checked["model_dir"], "tokenizer.json"))
    lines = _nonempty_lines(checked["dataset"], checked["max_lines"])
    mismatches = 0
    examples = []
    for number, line in lines:
        back = _encode_decode(tok, line)
        if back == line:
            continue
        mismatches += 1
        if len(examples) < checked["max_reported"]:
            # 符号化できなかった行は back を空にして報告する
            examples.append({"line": number, "text": line[:TEXT_LIMIT], "back": (back or "")[:TEXT_LIMIT]})
    return {"lines_checked": len(lines), "mismatches": mismatches, "ok": mismatches == 0, "examples": examples}
