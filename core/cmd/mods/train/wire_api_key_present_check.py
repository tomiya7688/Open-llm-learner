# API キーの設定有無を判定する操作（utility_api_key_present_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_api_key_present_check.neo_api_key_present_check の結果を、操作の入出力の形（dict で受けて結果を dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params から key を取り出す（無ければ None）","key が str でも None でもなければ ValueError にする","neo_api_key_present_check(key) を呼ぶ","戻り値が dict なら、そのまま返す。dict でなければ {\"result\": 戻り値} に包んで返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"key の型が str でも None でもない時"}}
from neo_api_key_present_check import neo_api_key_present_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_api_key_present_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"API キーの設定有無を判定し、結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","params から key を読む（無ければ None）","key が str でも None でもなければ ValueError","neo_api_key_present_check(key) の結果を返す（dict でなければ result で包む）"],"引数":{"params":"省略可能な dict。キー key に API キーの文字列か None を入れる。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数の戻り値が dict ならそのまま。それ以外は {\"result\": 戻り値}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"key が str でも None でもない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 関数の引数名 key と同じキーを取り出す。無ければ未設定（None）として扱う
    key = params.get("key")
    # 型ヒントは str | None のため、それ以外は値の誤りとして拒否する
    if key is not None and not isinstance(key, str):
        raise ValueError("key は str または None にしてください: %s" % type(key).__name__)

    result = neo_api_key_present_check(key)
    # 関数の戻り値が dict でなければ、呼び出し側の規格に合わせて result で包む
    if isinstance(result, dict):
        return result
    return {"result": result}
