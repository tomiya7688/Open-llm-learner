# 出力ファイル名を作る操作（utility_export_filename_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_export_name.export_filename の結果を、操作の入出力の形（dict で受けて filename を持つ dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","model と version が両方あり、文字列であることを確かめる","export_filename(model, version) を呼び、その結果を filename として返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"model または version が無い、または文字列でない時"}}
from neo_export_name import export_filename

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_export_filename_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"model と version から出力ファイル名を作り、filename を持つ dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","model と version を読み、無い・文字列でなければ ValueError","export_filename の結果を {\"filename\": 結果} で包む"],"引数":{"params":"model と version を持つ dict。省略可。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"filename\": 出力ファイル名の文字列}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"model または version が無い、または文字列でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の model と version を取り出し、無い・文字列でない時は値の誤りとして拒否する
    model = params.get("model")
    version = params.get("version")
    if not isinstance(model, str):
        raise ValueError("model は文字列で指定してください")
    if not isinstance(version, str):
        raise ValueError("version は文字列で指定してください")

    # 生成は export_filename に任せ、結果は新しい dict に入れて呼び出し側の値を共有しない
    return {"filename": export_filename(model, version)}
