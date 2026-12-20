# チャット画像の種の検査（utility_chat_image_seed_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_chat_image_seed_check の結果を、操作の入出力の形（params の dict から seed を取り出し、検査結果の dict を返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params に seed が無い、または int（bool を除く）でなければ ValueError にする","neo_chat_image_seed_check(seed) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"seed が無い時、または int でない時"}}
from neo_chat_image_seed_check import neo_chat_image_seed_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_chat_image_seed_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# {"責務":"params から seed を取り出し、int（bool を除く）であることを確かめる","処理":["seed が無ければ ValueError","bool または int 以外なら ValueError"],"引数":{"params":"seed を持つ dict。読むだけで変更しない"},"戻り値":{"型":"int","内容":"検査済みの seed"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"seed が無い時、または int でない時"}}
def _read_seed(params: dict) -> int:
    # 無い場合と型が違う場合は、どちらも値の誤りとして同じ例外にする
    if "seed" not in params:
        raise ValueError("params に seed がありません")
    seed = params["seed"]
    # bool は int の部分類なので、int 判定の前に明示的に弾く
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed は int で指定してください: %s" % type(seed).__name__)
    return seed


# {"責務":"チャット画像の種を検査し、検査結果の dict を返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","seed を取り出して型を確かめる","neo_chat_image_seed_check(seed) の結果をそのまま返す"],"引数":{"params":"seed（int）を持つ dict。省略可。中身は読まず変更もしない"},"戻り値":{"型":"dict","内容":"neo_chat_image_seed_check の結果（ok と problems を持つ）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"seed が無い時、または int でない時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 検査は新しい値を作らず、結果の dict をそのまま返す
    return neo_chat_image_seed_check(_read_seed(params))
