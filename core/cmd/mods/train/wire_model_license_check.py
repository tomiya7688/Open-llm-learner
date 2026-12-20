# モデルのライセンス名を確認する操作（utility_model_license_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_model_license_check.neo_model_license_check の結果を、操作の入出力の形（dict で受けて dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params の license_name が無い・文字列でない時は ValueError にする","neo_model_license_check(license_name) を呼び、その結果を返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"license_name が無い、または文字列でない時"}}
from neo_model_license_check import neo_model_license_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_model_license_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"license_name を指定してモデルのライセンスを確認し、その結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","license_name が無い・文字列でなければ ValueError","neo_model_license_check の結果をそのまま返す"],"引数":{"params":"license_name（文字列）を持つ dict。省略可。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_model_license_check の結果"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"license_name が無い、または文字列でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # license_name は必須で、文字列でなければならない
    if "license_name" not in params:
        raise ValueError("license_name は必須です")
    license_name = params["license_name"]
    if not isinstance(license_name, str):
        raise ValueError("license_name は文字列にしてください: %s" % type(license_name).__name__)

    # 判定本体の結果をそのまま返す（呼び出し側の params は変更しない）
    return neo_model_license_check(license_name)
