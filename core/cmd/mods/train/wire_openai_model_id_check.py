# 検査結果（ok と problems）を呼び出し側の規格に合わせて包む薄い層。モデル識別名の形式を確かめる neo_openai_model_id_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ。
# {"責務":{"module":"neo_openai_model_id_check.neo_openai_model_id_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","params から model_id を取り出す。キーの欠落と str 以外の型（bool を含む）は ValueError にする","neo_openai_model_id_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値が str でない時"}}
from neo_openai_model_id_check import neo_openai_model_id_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_openai_model_id_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名は neo 側の宣言（model_id）と同じにする
_TARGET = neo_openai_model_id_check


# {"責務":"params から model_id を取り出し、neo 側の検査を呼んで結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError にする","model_id が無ければ ValueError にする","model_id が str でなければ（bool を含む）ValueError にする","_TARGET を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"model_id（str）を持つ dict か省略。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_openai_model_id_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"model_id が無い時、または str でない時、または neo 側の型確認で失敗した時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # model_id の欠落を ValueError にする
    if "model_id" not in params:
        raise ValueError("必須のキーがありません: model_id")
    model_id = params["model_id"]
    # 型が str でない時（bool を含む）は ValueError にする
    if isinstance(model_id, bool) or not isinstance(model_id, str):
        raise ValueError(
            "model_id の型が合いません: str を期待しましたが %s でした"
            % type(model_id).__name__
        )

    # 呼び出し用の値は新しく作り、params 自体は変更しない
    result = _TARGET(model_id)

    # 戻り値が dict なら、そのまま返す
    if isinstance(result, dict):
        return result
    # dict 以外は {"result": 戻り値} に包む
    return {"result": result}
