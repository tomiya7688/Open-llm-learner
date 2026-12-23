# 方言の変換（dialect.to_standard・dialect.to_dialect）を、操作の入出力の形（dict で受けて dict で返す）に合わせて包む薄い層（U2105）。
# {"責務":{"module":"dialect の to_standard・to_dialect を、操作の入出力の形（text・region・direction を受け、{text, changes} を返す）に合わせて呼ぶ"},
#  "処理":["params が dict でなければ TypeError にする","text・region・direction の欠落と型違いは ValueError にする","direction が to_standard・to_dialect のどちらかを確かめる","対応する dialect の関数を呼び、その dict を返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、型が違う時、direction が不正な時、または dialect が region を拒否した時"}}
import dialect

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_dialect_op"

# 向きの名前と、呼び出す dialect の関数の対応（direction が取りうる値はこの二つだけ）
_DIRECTIONS = {
    "to_standard": dialect.to_standard,
    "to_dialect": dialect.to_dialect,
}


# {"責務":"params から文字列の値を取り出し、型を確かめる","処理":["params に key が無ければ ValueError にする","値が文字列でなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない","key":"取り出すキーの名前"},"戻り値":{"型":"str","内容":"取り出した値"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"キーが無い時、または値が文字列でない時"}}
def _str_param(params: dict, key: str) -> str:
    # 必須のキーが無ければ、どのキーかを含めて拒否する
    if key not in params:
        raise ValueError("必須のキーがありません: %s" % key)
    value = params[key]
    # 文字列でなければ、型違いとして拒否する（bool や数値を含む）
    if not isinstance(value, str):
        raise ValueError("%s の型が合いません: str を期待しましたが %s でした" % (key, type(value).__name__))
    return value


# {"責務":"方言の変換の操作を実行し、dialect の結果の dict を返す","処理":["params が dict かを確かめ、dict でなければ TypeError にする","text・region・direction を文字列として取り出す","direction を _DIRECTIONS で選び、不正なら ValueError にする","選んだ dialect の関数を text と region で呼ぶ"],"引数":{"params":"text・region・direction（文字列）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"dialect の結果（text と changes を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が違う時、direction が不正な時、または region が不正な時"}}
def run(params: dict) -> dict:
    # dict 以外は、キーを読めないので拒否する
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)
    text = _str_param(params, "text")
    region = _str_param(params, "region")
    direction = _str_param(params, "direction")
    # 向きは二つの値だけ受ける。それ以外は拒否する
    if direction not in _DIRECTIONS:
        raise ValueError("direction は to_standard か to_dialect にしてください")
    return _DIRECTIONS[direction](text, region)
