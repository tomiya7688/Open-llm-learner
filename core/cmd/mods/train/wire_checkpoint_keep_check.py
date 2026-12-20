# 保持件数の超過数を求める操作（utility_checkpoint_keep_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_checkpoint_keep_check の結果を、操作の入出力の形（dict で受けて keep_count を持つ dict で返す）に包む"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","keep と saved を取り出し、int（bool を除く）でなければ ValueError にする","neo_checkpoint_keep_check(keep, saved) の結果を keep_count として返す"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"keep / saved が無い時、または int でない時（bool を含む）"}}
from neo_checkpoint_keep_check import neo_checkpoint_keep_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_checkpoint_keep_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()


# 整数として受け付けるかを確認する。bool は int の仲間だが数値として扱わないため除く
# {"責務":"値が int（bool を除く）かを判定する","処理":["bool なら False","int なら True","それ以外は False"],"引数":{"value":"判定する値"},"戻り値":{"型":"bool","内容":"int（bool を除く）なら True"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
def _is_plain_int(value) -> bool:
    # bool は int の派生型なので、先に除外する
    if isinstance(value, bool):
        return False
    return isinstance(value, int)


# {"責務":"保持件数の超過数を求め、keep_count を持つ dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","keep と saved の有無と int であることを確認し、違えば ValueError","neo_checkpoint_keep_check(keep, saved) の結果を {\"keep_count\": 結果} で包む"],"引数":{"params":"keep と saved を持つ dict。省略可。呼び出し元の dict は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"{\"keep_count\": 消す件数（int）}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"keep / saved が無い時、または int でない時（bool を含む）"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 必須の keep と saved を確認する（無い時と int でない時は ValueError）
    if "keep" not in params:
        raise ValueError("keep が指定されていません")
    if "saved" not in params:
        raise ValueError("saved が指定されていません")
    keep = params["keep"]
    saved = params["saved"]
    if not _is_plain_int(keep):
        raise ValueError("keep は int で指定してください")
    if not _is_plain_int(saved):
        raise ValueError("saved は int で指定してください")

    # 超過数は新しい int として返すため、呼び出し側の値を共有しない
    return {"keep_count": neo_checkpoint_keep_check(keep, saved)}
