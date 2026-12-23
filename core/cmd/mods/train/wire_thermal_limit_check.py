# 温度が上限未満かを検査する操作（utility_thermal_limit_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_thermal_limit_check.check_thermal_limit を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","neo 側に型ヒントが無いため、宣言済みの型表（_PARAM_TYPES）で型を確かめ、必須キーの欠落と型違いは ValueError にする（数値の引数は float を期待し、int は受け入れ、bool は拒否する）","check_thermal_limit() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が宣言済みの型と合わない時"}}
import inspect

from neo_thermal_limit_check import check_thermal_limit

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_thermal_limit_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名は関数の宣言から読む
_TARGET = check_thermal_limit

# neo 側に型ヒントが無いため、ここで引数の型を宣言する（neo 側は変更しない）
# 数値の引数は float を期待する。int は float として受け入れ、bool は型違いにする
_PARAM_TYPES = {"temp": float, "limit": float}


# {"責務":"引数の値が宣言された型に合うかを確かめる","処理":["値が bool なら型違いとして ValueError にする","期待が float の時は int と float を受け入れ、それ以外は ValueError にする","期待が int や str の時は isinstance で確かめる"],"引数":{"name":"引数名（エラー文に使う）","value":"params から取り出した値（変更しない）","expected":"宣言された型（type）"},"戻り値":{"型":"なし","内容":"合えば何もしない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"値の型が宣言と合わない時"}}
def _check_type(name, value, expected):
    # bool は int の部分型だが、数値の引数としては型違いにする
    if isinstance(value, bool):
        raise ValueError("%s の型が合いません: %s を期待しましたが bool でした" % (name, expected.__name__))
    # float の引数は int も受け入れる（数値としては同じ扱い）
    if expected is float and isinstance(value, int):
        return
    if not isinstance(value, expected):
        raise ValueError(
            "%s の型が合いません: %s を期待しましたが %s でした"
            % (name, expected.__name__, type(value).__name__)
        )


# {"責務":"関数の引数名と宣言済みの型から、params の値を取り出して検査する","処理":["_TARGET の引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","値を _check_type で宣言された型と照らす","検査を通った値だけを新しい dict に入れる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名を読む
    sig = inspect.signature(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 宣言された型に合うかを確かめる
        _check_type(name, value, _PARAM_TYPES[name])
        kwargs[name] = value
    return kwargs


# {"責務":"温度の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、check_thermal_limit() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"temp（現在の温度）と limit（上限）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"check_thermal_limit の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、型が合わない時、または neo 側で NaN が見つかった時"}}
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
