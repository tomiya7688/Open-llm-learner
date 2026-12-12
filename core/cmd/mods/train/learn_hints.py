# 学習の失敗の符号と、利用者向けの日本語の対処文（U542）。文言は固定の表（符号 → 文）で持ち、学習画面に出す。
# {"責務":{"module":"失敗の理由の文字列を符号に分類し、符号ごとの対処文（何が足りないか・次に何をするか）を返す"},
#  "処理":["classify: 失敗の文字列から符号を決める","hint_for: 符号から対処文を引く","error_fields: HTTP の失敗の応答に足す code・hint を作る"],
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "補足":["INVALID_INPUT・PYTHON_UNAVAILABLE・TRAIN_FAILED は MOD（Go）の符号表（TestStderrToCodeTable）と同じ名前。OUT_OF_MEMORY・DISK_FULL は配信側で TRAIN_FAILED をさらに分けたもの"]}

INVALID_INPUT = "INVALID_INPUT"
PYTHON_UNAVAILABLE = "PYTHON_UNAVAILABLE"
OUT_OF_MEMORY = "OUT_OF_MEMORY"
DISK_FULL = "DISK_FULL"
TRAIN_FAILED = "TRAIN_FAILED"

# {"責務":{"HINTS":"符号 → 対処文の固定の表。各文は「何が足りないか」と「次に何をすればいいか」の 1〜2 文"}}
HINTS = {
    INVALID_INPUT: "入力の値に誤りがあります。赤く示された項目を直して、もう一度開始してください。",
    PYTHON_UNAVAILABLE: "学習に必要な部品（torch）が見つかりません。学習用の環境を入れてから、もう一度開始してください。",
    OUT_OF_MEMORY: "メモリが足りません。上の「用途」でより小さいものを選ぶか、詳細設定で退避先を指定して、もう一度開始してください。",
    DISK_FULL: "保存先の空き容量が足りません。別の保存先か退避先に空きのある場所を指定するか、不要なファイルを消してから、もう一度開始してください。",
    TRAIN_FAILED: "学習が途中で失敗しました。進捗の最後の行を確かめ、用途を小さくして試すか、チェックポイントから再開してください。",
}

# {"責務":{"_PATTERNS":"失敗の文字列に含まれる語（小文字）→ 符号の順序つきの表。先に当たったものを使う"}}
_PATTERNS = (
    (OUT_OF_MEMORY, ("out of memory", "outofmemory", "memoryerror", "cannot allocate memory", "bad_alloc")),
    (DISK_FULL, ("no space left", "errno 28", "enospc", "disk quota", "disk full")),
    (PYTHON_UNAVAILABLE, ("no module named 'torch'", 'no module named "torch"')),
)


# {"責務":{"classify":"失敗の理由の文字列から符号を決める"},
#  "処理":["入力の誤り（InputError）なら INVALID_INPUT","表の語を小文字で部分一致させ、先に当たった符号を返す","どれにも当たらなければ TRAIN_FAILED"],
#  "引数":{"message":"失敗の理由（文字列。文字列でなければ空として扱う）","is_input_error":"入力の誤りか"},"戻り値":{"code":"符号の文字列"},"副作用":"なし","エラー":"なし"}
def classify(message, is_input_error=False):
    if is_input_error:
        return INVALID_INPUT
    text = message.lower() if isinstance(message, str) else ""
    for code, words in _PATTERNS:
        if any(w in text for w in words):
            return code
    return TRAIN_FAILED


# {"責務":{"hint_for":"符号から対処文を引く"},"引数":{"code":"符号"},"戻り値":{"hint":"対処文。未知の符号は TRAIN_FAILED の文"},"副作用":"なし","エラー":"なし"}
def hint_for(code):
    return HINTS.get(code, HINTS[TRAIN_FAILED])


# {"責務":{"error_fields":"失敗の応答（error に足す）code と hint の辞書を作る"},
#  "引数":{"message":"失敗の理由","is_input_error":"入力の誤りか"},"戻り値":{"fields":"{code, hint}"},"副作用":"なし","エラー":"なし"}
def error_fields(message, is_input_error=False):
    code = classify(message, is_input_error)
    return {"code": code, "hint": hint_for(code)}
