# 1文字の文字種を判定する操作（utility_classify_char_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"detect_language_family.classify_char の結果を、操作の入出力の形（dict で ch を受けて kind を持つ dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","ch が無ければ ValueError にする","ch が文字列で長さ 1 でなければ ValueError にする","classify_char(ch) を呼び、その結果を kind として返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"ch が無い時、または文字列で長さ 1 でない時"}}
from detect_language_family import classify_char

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_classify_char_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"1文字の文字種を判定し、kind を持つ dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","ch が無い、または文字列で長さ 1 でなければ ValueError","classify_char(ch) の結果を {\"kind\": 結果} で包む"],"引数":{"params":"ch（長さ 1 の文字列）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"kind\": 文字種の名前}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"ch が無い時、または長さ 1 の文字列でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # ch は必須で、文字列の 1 文字だけを受け付ける
    if "ch" not in params:
        raise ValueError("ch は必須です")
    ch = params["ch"]
    if not isinstance(ch, str) or len(ch) != 1:
        raise ValueError("ch は長さ 1 の文字列にしてください")

    # 判定結果は新しい dict に包んで返し、呼び出し側の params は変更しない
    return {"kind": classify_char(ch)}
