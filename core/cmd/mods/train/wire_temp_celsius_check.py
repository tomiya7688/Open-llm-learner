# 摂氏温度の検査（utility_temp_celsius_check_op）を、呼び出し側の規格に合わせて包む薄い層。neo_temp_celsius_check.check_temp_celsius を呼び、入出力の形（dict で受けて dict で返す）を揃える。
# {"責務":{"module":"neo_temp_celsius_check.check_temp_celsius を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数値の型違いとして扱い、float の引数には int を受け入れる）","check_temp_celsius() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が関数の型ヒントと合わない時"}}
import inspect
import typing

from neo_temp_celsius_check import check_temp_celsius

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_temp_celsius_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名と型ヒントはこの関数の宣言から読む
_TARGET = check_temp_celsius


# {"責務":"関数の引数名と型ヒントから、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","型ヒントが float の時は int と float を受け入れ、bool は型違いとして ValueError にする","型ヒントが int の時は bool を型違いとして ValueError にする","その他の型ヒントは isinstance で確かめ、合わなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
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
        expected = hints.get(name, inspect.Parameter.empty)
        if expected is float:
            # 温度は小数でも整数でも良い。ただし bool は数値として扱わない
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(
                    "%s の型が合いません: float を期待しましたが %s でした"
                    % (name, type(value).__name__)
                )
        elif expected is int:
            # bool は int の部分型だが、整数の引数としては型違いにする
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(
                    "%s の型が合いません: int を期待しましたが %s でした"
                    % (name, type(value).__name__)
                )
        elif expected is not inspect.Parameter.empty and isinstance(expected, type):
            # その他の型ヒントは isinstance で確かめる
            if not isinstance(value, expected):
                raise ValueError(
                    "%s の型が合いません: %s を期待しましたが %s でした"
                    % (name, expected.__name__, type(value).__name__)
                )
        kwargs[name] = value
    return kwargs


# {"責務":"摂氏温度を検査し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、check_temp_celsius() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"temp_c（摂氏の温度。int または float）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"check_temp_celsius の結果（ok・problems・level を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"temp_c が無い時、または型が合わない時（bool を含む）"}}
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
