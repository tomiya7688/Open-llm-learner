# 説明書の節の検査（utility_model_card_section_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_model_card_section_check.neo_model_card_section_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は int の型違いとして扱い、list[str] の要素が str でない時も ValueError にする）","neo_model_card_section_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時"}}
import inspect
import typing

from neo_model_card_section_check import neo_model_card_section_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_model_card_section_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_model_card_section_check


# {"責務":"型ヒントから、値が期待する型に合うかを確かめる（list[X] は要素の型も確かめる）","処理":["型ヒントが list[X] の形なら、値が list か確かめ、各要素が X か確かめる","型ヒントが int なのに値が bool の時は型違いにする","型ヒントが単純な型なら isinstance で確かめる"],"引数":{"name":"引数の名前（エラー文に使う）","value":"呼び出し側から渡された値","expected":"解決済みの型ヒント"},"戻り値":{"型":"なし","内容":"型が合えば何もしない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"型が合わない時"}}
def _check_type(name: str, value, expected) -> None:
    # 添字付きの型（list[str] など）は origin（list）と引数（str）に分ける
    origin = typing.get_origin(expected)
    if origin is list:
        if not isinstance(value, list):
            raise ValueError("%s の型が合いません: list を期待しましたが %s でした" % (name, type(value).__name__))
        # 要素の型も確かめる（要素の型ヒントが無ければ要素は見ない）
        args = typing.get_args(expected)
        if args and isinstance(args[0], type):
            for item in value:
                if not isinstance(item, args[0]):
                    raise ValueError(
                        "%s の要素の型が合いません: %s を期待しましたが %s でした"
                        % (name, args[0].__name__, type(item).__name__)
                    )
        return
    # 単純な型は isinstance で確かめる
    if isinstance(expected, type):
        # bool は int の部分型だが、整数の引数としては型違いにする
        if expected is int and isinstance(value, bool):
            raise ValueError("%s の型が合いません: int を期待しましたが bool でした" % name)
        if not isinstance(value, expected):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, expected.__name__, type(value).__name__)
            )


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ、既定値が無い引数は ValueError にし、既定値のある引数は省略する","値があれば _check_type で型を確かめる","検査を通った値を新しい dict に入れる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と型ヒントを読む
    sig = inspect.signature(_TARGET)
    # 型ヒントが文字列になっても解決した型を使えるように、get_type_hints で読む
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
        if expected is not inspect.Parameter.empty:
            _check_type(name, value, expected)
        kwargs[name] = value
    return kwargs


# {"責務":"説明書の節の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_model_card_section_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"sections（説明書の節の名前の list[str]）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が合わない時"}}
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
