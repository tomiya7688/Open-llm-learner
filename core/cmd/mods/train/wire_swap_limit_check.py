# 退避量が上限以下かを判定する操作（utility_swap_limit_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_swap_limit_check.neo_swap_limit_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数値の型違いとして扱い、int は float の引数に使える）","neo_swap_limit_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時（bool を含む）。neo 側の検査（負・有限でない値）もそのまま ValueError になる"}}
import inspect
import typing

from neo_swap_limit_check import neo_swap_limit_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_swap_limit_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_swap_limit_check


# {"責務":"値が宣言された型に合うかを確かめる","処理":["expected が bool を含む時は型違いにする","expected が float の時は int も受け入れる（数値として扱う）","それ以外は isinstance で確かめる"],"引数":{"name":"エラー文に出す引数名","value":"確認する値","expected":"宣言された型"},"戻り値":{"型":"なし","内容":"問題があれば例外を送出する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"型が合わない時（bool を含む）"}}
def _check_type(name: str, value, expected) -> None:
    # bool は int の部分型だが、数値の引数としては型違いにする
    if isinstance(value, bool):
        raise ValueError("%s の型が合いません: %s を期待しましたが bool でした" % (name, expected.__name__))
    # float の引数には int も使えるようにする（neo 側も数値として扱う）
    if expected is float and isinstance(value, int):
        return
    if not isinstance(value, expected):
        raise ValueError(
            "%s の型が合いません: %s を期待しましたが %s でした"
            % (name, expected.__name__, type(value).__name__)
        )


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","型ヒントがあれば _check_type で型を確かめる","検査を通った値を新しい dict に入れる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # 型ヒントを解決して使う（文字列の型ヒントにも対応する）
    hints = typing.get_type_hints(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 型ヒントがあれば、その型に合うかを確かめる
        expected = hints.get(name, inspect.Parameter.empty)
        if expected is not inspect.Parameter.empty and isinstance(expected, type):
            _check_type(name, value, expected)
        kwargs[name] = value
    return kwargs


# {"責務":"退避量が上限以下かを判定し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_swap_limit_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"offload_gb（退避量 GB）と limit_gb（上限 GB）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"判定結果（ok または 上限を超える）を result に包んだ dict"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時、または neo 側の検査（負・有限でない値）に通らない時"}}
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
    # dict 以外（文字列など）は {"result": 戻り値} に包む
    return {"result": result}
