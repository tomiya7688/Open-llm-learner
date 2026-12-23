# 記録の間隔（手数）が 1 以上 100000 以下か検査する操作（utility_train_log_every_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_train_log_every_check.neo_train_log_every_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は int の型違いとして扱う）","neo 関数を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が宣言と合わない時"}}
import inspect

from neo_train_log_every_check import neo_train_log_every_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_train_log_every_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数
_TARGET = neo_train_log_every_check

# neo 側に型ヒントが無いため、引数の型をここで宣言する（neo 側は変更しない）
_DECLARED_TYPES = {"every": int}


# {"責務":"関数の引数名と宣言された型から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無く既定値も無ければ ValueError にする","宣言された型が int なのに値が bool の時は、型違いとして ValueError にする","宣言された型と値の型が合わなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名と既定値の有無を読む
    sig = inspect.signature(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は ValueError にする（既定値を持つ引数は省略可）
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 宣言された型があれば、その型に合うかを確かめる
        expected = _DECLARED_TYPES.get(name)
        if expected is not None:
            # bool は int の部分型だが、整数の引数としては型違いにする
            if expected is int and isinstance(value, bool):
                raise ValueError("%s の型が合いません: int を期待しましたが bool でした" % name)
            if not isinstance(value, expected):
                raise ValueError(
                    "%s の型が合いません: %s を期待しましたが %s でした"
                    % (name, expected.__name__, type(value).__name__)
                )
        kwargs[name] = value
    return kwargs


# {"責務":"記録の間隔の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo 関数を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"every（記録の間隔、int）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo 関数の結果（ok と problems を持つ dict）、または {\"result\": 値}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が宣言と合わない時"}}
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
