# 失敗の符号と、利用者向けの日本語の対処文の対応表（U711）。「何が起きたか」と「何をすればよいか」を符号ごとに持つ。
# {"責務":{"module":"失敗の理由を符号に分け、符号ごとに何が起きたか・何をすればよいかを返す。learn_hints（U542）の符号と文を土台に、GPU の記憶の不足・GPU が使えない・書き込めない を足す"},
#  "処理":["classify: 失敗の文字列から符号を決める（GPU 系を先に見て、残りは learn_hints に任せる）","describe: 符号から {what, todo, hint} を引く","error_fields: HTTP の失敗の応答に足す code・hint を作る"],
#  "副作用":{"ファイル":"なし","通信":"なし"},"補足":["learn_hints.error_fields と同じ形（code・hint）を返し、serve_main が使う","符号の名前は learn_hints と同じ。OUT_OF_VRAM・GPU_UNAVAILABLE・PERMISSION_DENIED を足した"]}
import learn_hints

OUT_OF_VRAM = "OUT_OF_VRAM"
GPU_UNAVAILABLE = "GPU_UNAVAILABLE"
PERMISSION_DENIED = "PERMISSION_DENIED"

# {"責務":{"TABLE":"符号 → (何が起きたか, 何をすればよいか) の固定の表。各文は 1 文で、利用者が次の行動を選べる書き方にする"}}
TABLE = {
    learn_hints.INVALID_INPUT: ("入力の値に誤りがあります。", "赤く示された項目を直して、もう一度開始してください。"),
    learn_hints.PYTHON_UNAVAILABLE: ("学習に必要な部品（torch）が見つかりません。", "学習用の環境を入れてから、もう一度開始してください。"),
    learn_hints.OUT_OF_MEMORY: ("メモリ（RAM）が足りません。", "学習の規模を下げるため、上の「用途」でより小さいものを選ぶか、詳細設定で退避先を指定して、もう一度開始してください。他のアプリを閉じるのも有効です。"),
    OUT_OF_VRAM: ("GPU の記憶（VRAM）が足りません。", "用途を小さくするか、バッチの大きさを下げて、もう一度開始してください。GPU を使う他のアプリを閉じるのも有効です。"),
    GPU_UNAVAILABLE: ("GPU が見つからないか、使えません。", "GPU のドライバと学習用の環境を確かめてください。急ぐ必要がなければ、CPU のまま小さい用途で開始できます。"),
    learn_hints.DISK_FULL: ("保存先の空き容量が足りません。", "別の保存先か退避先に空きのある場所を指定するか、不要なファイルを消してから、もう一度開始してください。"),
    PERMISSION_DENIED: ("保存先に書き込めません。", "書き込める場所（自分のフォルダ）を保存先に指定して、もう一度開始してください。"),
    learn_hints.TRAIN_FAILED: ("学習が途中で失敗しました。", "進捗の最後の行を確かめ、用途を小さくして試すか、チェックポイントから再開してください。"),
}

# {"責務":{"_PATTERNS":"失敗の文字列に含まれる語（小文字）→ 符号の順序つきの表。先に当たったものを使う。GPU の記憶の不足は RAM の不足より先に見る"}}
_PATTERNS = (
    (OUT_OF_VRAM, ("cuda out of memory", "hip out of memory", "mps backend out of memory", "cuda error: out of memory")),
    (GPU_UNAVAILABLE, ("no cuda gpus are available", "cuda driver version is insufficient", "torch not compiled with cuda", "cuda initialization", "no hip gpus")),
    (PERMISSION_DENIED, ("permission denied", "errno 13", "permissionerror", "read-only file system")),
)


# {"責務":{"classify":"失敗の理由の文字列から符号を決める"},
#  "処理":["入力の誤りなら INVALID_INPUT","GPU 系・書き込み不可の語を表の順に探す","どれにも当たらなければ learn_hints.classify（メモリ・容量・torch・既定）に任せる"],
#  "引数":{"message":"失敗の理由（文字列でなければ空として扱う）","is_input_error":"入力の誤りか"},"戻り値":{"code":"符号の文字列"},"副作用":"なし","エラー":"なし"}
def classify(message, is_input_error=False):
    if is_input_error:
        return learn_hints.INVALID_INPUT
    text = message.lower() if isinstance(message, str) else ""
    for code, words in _PATTERNS:
        if any(w in text for w in words):
            return code
    return learn_hints.classify(message, False)


# {"責務":{"describe":"符号から対処文を引く"},"引数":{"code":"符号（未知は TRAIN_FAILED の文）"},
#  "戻り値":{"doc":"what（何が起きたか）・todo（何をすればよいか）・hint（両方をつないだ一文）"},"副作用":"なし","エラー":"なし"}
def describe(code):
    what, todo = TABLE.get(code, TABLE[learn_hints.TRAIN_FAILED])
    return {"what": what, "todo": todo, "hint": what + todo}


# 表に無い符号に出す一般的な案内（U950）。学習画面とチャット画面の両方が、対処文が無い時に使う。
GENERIC_HINT = "うまくいきませんでした。少し待ってから、もう一度試してください。繰り返す時は、用途を小さくするか、別の保存先を指定してください。"


# {"責務":{"display_hint":"画面に出す対処文を符号から引く（表に無い符号は一般的な案内）"},
#  "引数":{"code":"符号（表に無い文字列でもよい）"},"戻り値":{"hint":"表の hint。表に無ければ GENERIC_HINT"},"副作用":"なし","エラー":"なし"}
def display_hint(code):
    if code in TABLE:
        return describe(code)["hint"]
    return GENERIC_HINT


# {"責務":{"error_fields":"失敗の応答（error に足す）code と hint の辞書を作る"},
#  "引数":{"message":"失敗の理由","is_input_error":"入力の誤りか"},"戻り値":{"fields":"{code, hint}"},"副作用":"なし","エラー":"なし"}
def error_fields(message, is_input_error=False):
    code = classify(message, is_input_error)
    return {"code": code, "hint": describe(code)["hint"]}
