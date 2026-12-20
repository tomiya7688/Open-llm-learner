# モデルが利用可能メモリに載るかを判定する操作（utility_model_fit_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_model_fit_check の判定結果を、操作の入出力の形（params の dict を受けて判定 dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","model_gb と avail_gb が無い、または数値（bool を除く）でなければ ValueError にする","neo_model_fit_check(model_gb, avail_gb) を呼び、その結果を返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"model_gb / avail_gb が無い、または数値でない時"}}
from neo_model_fit_check import neo_model_fit_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_model_fit_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"必須の数値 params[key] を取り出し、無い・数値でない時は ValueError にする","処理":["key が無ければ ValueError","bool または int/float 以外なら ValueError","数値ならそのまま返す"],"引数":{"params":"読むだけの dict","key":"取り出す項目名"},"戻り値":{"型":"int または float","内容":"params[key] の値"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"key が無い、または数値でない時"}}
def _required_number(params: dict, key: str):
    # 項目が無ければ必須の欠落として扱う
    if key not in params:
        raise ValueError("%s は必須です" % key)
    value = params[key]
    # bool は int の仲間だが数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("%s は数値で指定してください: %s" % (key, type(value).__name__))
    return value


# {"責務":"モデルの必要メモリと利用可能メモリから、載るかどうかの判定結果を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","model_gb と avail_gb を必須の数値として取り出す","neo_model_fit_check に渡し、その結果をそのまま返す"],"引数":{"params":"model_gb（GB の数値）と avail_gb（GB の数値）を持つ dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_model_fit_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"model_gb / avail_gb が無い、または数値でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（呼び出し側の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の数値を取り出す（欠落や型違いはここで ValueError になる）
    model_gb = _required_number(params, "model_gb")
    avail_gb = _required_number(params, "avail_gb")

    # 判定本体へ渡し、その結果を変えずに返す
    return neo_model_fit_check(model_gb, avail_gb)
