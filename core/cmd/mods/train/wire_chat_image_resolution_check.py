# チャット画像の解像度を検査する操作（utility_chat_image_resolution_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_chat_image_resolution_check の検査を、操作の入出力の形（params の dict から width と height を読み、検査結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","width と height が無い、または int（bool を除く）でない時は ValueError にする","neo_chat_image_resolution_check(width, height) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"width か height が無い、または int でない時"}}
from neo_chat_image_resolution_check import neo_chat_image_resolution_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_chat_image_resolution_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"画像の幅と高さを検査し、検査結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","width と height を必須の int（bool を除く）として取り出す","neo_chat_image_resolution_check で検査し、その結果を返す"],"引数":{"params":"width と height を持つ dict か省略。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_chat_image_resolution_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"width か height が無い、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の width と height を、int（bool は除く）として順に取り出す
    values = {}
    for name in ("width", "height"):
        if name not in params:
            raise ValueError("%s は必須です" % name)
        value = params[name]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("%s は int で指定してください" % name)
        values[name] = value

    # 検査は neo 側に任せ、その結果の dict をそのまま返す
    return neo_chat_image_resolution_check(values["width"], values["height"])
