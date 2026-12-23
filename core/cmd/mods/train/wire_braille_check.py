# 点字の出力（braille.to_braille）を、操作の入出力の形（dict で受けて dict で返す）に合わせて包む薄い層（U2103）。
# {"責務":{"module":"braille.to_braille を、操作の入出力の形（params の text を受け、{\"braille\": 点字} を返す）に合わせて呼ぶ"},
#  "処理":["params が dict でなければ TypeError にする","必須キー text の欠落と型違いは ValueError にする","braille.to_braille を呼び、結果を {\"braille\": 点字} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"text が無い時、または text が文字列でない時"}}
import braille

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_braille_op"


# {"責務":"params から文字列の値 text を取り出し、型を確かめる","処理":["params に text が無ければ ValueError にする","text が文字列でなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"str","内容":"取り出した text"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"text が無い時、または文字列でない時"}}
def _text_param(params: dict) -> str:
    # 必須のキーが無ければ、どのキーかを含めて拒否する
    if "text" not in params:
        raise ValueError("必須のキーがありません: text")
    text = params["text"]
    # 文字列でなければ変換できないので拒否する（bool や数値を含む）
    if not isinstance(text, str):
        raise ValueError("text の型が合いません: str を期待しましたが %s でした" % type(text).__name__)
    return text


# {"責務":"点字の変換の操作を実行し、結果を dict で返す","処理":["params が dict かを確かめ、dict でなければ TypeError にする","_text_param で text を取り出す","braille.to_braille で点字の文字列にする","結果を {\"braille\": 点字} に包む"],"引数":{"params":"text（文字列）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"braille\": 点字の文字列}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"text が無い時、文字列でない時、または braille.to_braille が拒否した時（対応しない文字、長すぎる入力）"}}
def run(params: dict) -> dict:
    # dict 以外は、キーを読めないので拒否する
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)
    text = _text_param(params)
    return {"braille": braille.to_braille(text)}
