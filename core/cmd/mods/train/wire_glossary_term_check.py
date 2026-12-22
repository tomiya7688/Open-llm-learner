# 用語が空でなく 30 字以下かを確かめる操作（utility_glossary_term_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_glossary_term_check.neo_glossary_term_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","キー term を params から取り出し、欠落と str 以外の型は ValueError にする","neo_glossary_term_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"term が無い時、または term が str でない時"}}
import inspect

from neo_glossary_term_check import neo_glossary_term_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_glossary_term_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数
_TARGET = neo_glossary_term_check

# 引数名と型の対応。neo 側は型ヒントを持たないため、ここで str を明示する
_ARG_TYPES = {"term": str}


# {"責務":"関数の引数名と型から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","値が str でなければ型違いとして ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名を読み、型は _ARG_TYPES で確かめる
    sig = inspect.signature(_TARGET)
    kwargs = {}
    for name in sig.parameters:
        # キーが無い時は ValueError にする
        if name not in params:
            raise ValueError("必須のキーがありません: %s" % name)
        value = params[name]
        expected = _ARG_TYPES.get(name)
        # 型が合わない時は ValueError にする
        if expected is not None and not isinstance(value, expected):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, expected.__name__, type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"用語の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_glossary_term_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"term（str）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_glossary_term_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"term が無い時、または term が str でない時"}}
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
