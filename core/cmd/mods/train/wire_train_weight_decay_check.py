# 重みの減衰（decay）が 0.0 以上 0.5 以下かを検査する操作（utility_train_weight_decay_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_train_weight_decay_check.neo_train_weight_decay_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数の型違いとして扱う）","neo 関数は型ヒントが無いため、宣言済みの型の表（_DECLARED_TYPES）で型を確かめる","neo 関数を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が宣言と合わない時"}}
import inspect

from neo_train_weight_decay_check import neo_train_weight_decay_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_train_weight_decay_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。neo 側に型ヒントが無いため、引数名と型は下の表で宣言する
_TARGET = neo_train_weight_decay_check

# 引数名 → 宣言された型。neo 関数に型ヒントが無いので、ここで型を決める
_DECLARED_TYPES = {"decay": float}


# {"責務":"引数の値が宣言された型に合うかを確かめる","処理":["expected が float の時は int と float を受け入れる（int は float の代わりに使える）","expected が int の時は int だけを受け入れる","bool は数として扱わず、int と float の両方で型違いにする"],"引数":{"name":"引数名（エラー文に使う）","value":"検査する値","expected":"宣言された型（int または float）"},"戻り値":{"型":"なし","内容":"型が合えば何もしない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"型が合わない時（bool を含む）"}}
def _check_declared_type(name, value, expected):
    # bool は int の部分型だが、数の引数としては型違いにする
    if isinstance(value, bool):
        raise ValueError("%s の型が合いません: %s を期待しましたが bool でした" % (name, expected.__name__))
    # float の枠には int も入れてよい（例: 0 は 0.0 と同じ扱い）
    if expected is float and isinstance(value, (int, float)):
        return
    if expected is int and isinstance(value, int):
        return
    raise ValueError(
        "%s の型が合いません: %s を期待しましたが %s でした"
        % (name, expected.__name__, type(value).__name__)
    )


# {"責務":"neo 関数の引数名と宣言された型から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","宣言された型があれば _check_declared_type で型を確かめる","検査を通った値だけを新しい dict に入れる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が宣言と合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 関数の宣言から引数名を読む
    sig = inspect.signature(_TARGET)
    kwargs = {}
    for name, param in sig.parameters.items():
        # キーが無い時は、既定値が無ければ ValueError にする
        if name not in params:
            if param.default is inspect.Parameter.empty:
                raise ValueError("必須のキーがありません: %s" % name)
            continue
        value = params[name]
        # 宣言された型があれば、その型に合うかを確かめる
        expected = _DECLARED_TYPES.get(name)
        if expected is not None:
            _check_declared_type(name, value, expected)
        kwargs[name] = value
    return kwargs


# {"責務":"重みの減衰の検査結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo 関数を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"decay（重みの減衰の数）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo 関数の結果（ok と problems を持つ dict）、または {\"result\": 値}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が宣言と合わない時"}}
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
