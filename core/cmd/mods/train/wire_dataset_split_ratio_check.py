# データ分割比率の確認操作（utility_dataset_split_ratio_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_dataset_split_ratio_check の結果を、操作の入出力の形（dict で受けて dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","train・valid・test の必須と数値（bool を除く）を確かめ、足りなければ ValueError にする","neo_dataset_split_ratio_check(train, valid, test) の結果をそのまま返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"train・valid・test のいずれかが無い、または数値でない時"}}
import math

from neo_dataset_split_ratio_check import neo_dataset_split_ratio_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_dataset_split_ratio_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 必須の割合のキー（この順で確かめる）
_REQUIRED_KEYS = ("train", "valid", "test")


# {"責務":"データ分割の割合を取り出して検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","train・valid・test が揃い、数値（bool を除く）か確かめる","neo_dataset_split_ratio_check の結果をそのまま返す"],"引数":{"params":"train・valid・test を持つ dict。省略可。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_dataset_split_ratio_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値が数値でない時（bool を含む）"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う（引数の dict は作り直さず、読むだけにする）
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須キーの有無と数値であることを、呼び出し前に確かめる
    values = {}
    for key in _REQUIRED_KEYS:
        if key not in params:
            raise ValueError("%s は必須です" % key)
        value = params[key]
        # bool は int の一種だが、割合としては扱わない
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("%s は数値で指定してください" % key)
        # NaN・無限大も数値として扱わず、ここで弾く
        if not math.isfinite(value):
            raise ValueError("%s は有限な値である必要があります" % key)
        values[key] = value

    # 検査本体の結果をそのまま返す（呼び出し側の params は共有しない）
    return neo_dataset_split_ratio_check(values["train"], values["valid"], values["test"])
