# 補足の件数が上限以下かを確かめる操作（utility_footnote_count_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_footnote_count_check.neo_footnote_count_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","count と limit を params から取り出し、欠落と型違い（bool を含む）は ValueError にする","neo_footnote_count_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"count か limit が無い時、または型が int でない時（bool を含む）、または neo 側の検査で範囲外や矛盾が見つかった時"}}
from neo_footnote_count_check import neo_footnote_count_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_footnote_count_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。neo 側には型ヒントが無いため、必須の引数名はここで定める
_TARGET = neo_footnote_count_check

# 必須の引数名（neo_footnote_count_check の引数と同じ名前）
_REQUIRED_KEYS = ("count", "limit")


# {"責務":"params から count と limit を取り出し、欠落と型違いを確かめる","処理":["count と limit の順に、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","値が int でない、または bool の時は ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が int でない時（bool を含む）"}}
def _build_kwargs(params: dict) -> dict:
    kwargs = {}
    for name in _REQUIRED_KEYS:
        # キーが無ければ必須の欠落として ValueError にする
        if name not in params:
            raise ValueError("必須のキーがありません: %s" % name)
        value = params[name]
        # bool は int の部分型だが、件数や上限としては型違いにする
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(
                "%s の型が合いません: int を期待しましたが %s でした"
                % (name, type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"補足の件数が上限以下かを確かめ、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_footnote_count_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"count（int）と limit（int）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo の結果（ok と problems を持つ dict）。dict 以外は {\"result\": 値} に包む"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が int でない時、または neo 側で件数が 0 未満・上限が 1 未満の時"}}
def run(params: dict = _OMITTED) -> dict:
    # 省略された時は空の dict として扱う
    if params is _OMITTED:
        params = {}
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください: %s" % type(params).__name__)

    # 呼び出し用の引数は新しい dict に作り、params 自体は変更しない
    kwargs = _build_kwargs(params)
    result = _TARGET(**kwargs)

    # 戻り値が dict なら、そのまま返す
    if isinstance(result, dict):
        return result
    # dict 以外は {"result": 戻り値} に包む
    return {"result": result}
