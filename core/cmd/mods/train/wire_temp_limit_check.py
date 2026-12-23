# 温度上限の検査（neo_temp_limit_check）を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ薄い層。
# {"責務":{"module":"neo_temp_limit_check.neo_temp_limit_check を、操作の入出力の形に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数値の型違いとして扱い、float の引数には int も受け付ける）","neo_temp_limit_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時"}}
import inspect
import typing

from neo_temp_limit_check import neo_temp_limit_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_temp_limit_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = neo_temp_limit_check


# {"責務":"1つの引数について、params の値が関数の型ヒントに合うかを確かめる","処理":["型ヒントが float の時は int と float を受け付け、bool は拒否する","型ヒントが int の時は bool を拒否する","それ以外の型ヒントは isinstance で確かめる"],"引数":{"name":"引数の名前（エラー文に使う）","value":"params から取り出した値","expected":"関数の型ヒント（型でなければ検査しない）"},"戻り値":{"型":"なし","内容":"合えば何もしない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"型が合わない時"}}
def _check_type(name: str, value, expected) -> None:
    # bool は int の部分型なので、数値の引数としては先に拒否する
    if expected in (int, float) and isinstance(value, bool):
        raise ValueError("%s の型が合いません: 数値を期待しましたが bool でした" % name)
    # float の引数は int も受け付ける（数値として扱えるため）
    if expected is float:
        if not isinstance(value, (int, float)):
            raise ValueError(
                "%s の型が合いません: float を期待しましたが %s でした"
                % (name, type(value).__name__)
            )
        return
    if not isinstance(value, expected):
        raise ValueError(
            "%s の型が合いません: %s を期待しましたが %s でした"
            % (name, expected.__name__, type(value).__name__)
        )


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","型ヒントがあり、型として検査できる時は _check_type で確かめる","検査を通った値を新しい dict に入れる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名を読み、型ヒントは解決した形で読む（文字列の型ヒントにも対応する）
    sig = inspect.signature(_TARGET)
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


# {"責務":"温度上限の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_temp_limit_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"temp（現在の温度）と limit（温度の上限）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo_temp_limit_check の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が合わない時、または neo 側で有限でない値が見つかった時"}}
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
