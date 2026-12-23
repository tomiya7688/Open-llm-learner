# 学習の上限時間（hours）が 0.0 より大きく 720.0 以下かを検査する操作（utility_train_budget_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_train_budget_check.neo_train_budget_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","関数の引数名と同じキーを params から取り出し、必須キーの欠落と型違いは ValueError にする（bool は数値の型違いとして扱う）","neo_train_budget_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が宣言した型と合わない時"}}
import inspect

from neo_train_budget_check import neo_train_budget_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_train_budget_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。引数名は関数の宣言から読む
_TARGET = neo_train_budget_check

# 型ヒントが無い引数の宣言型の表（引数名 → 型）。neo 側に型ヒントが無いので、ここで決める
_DECLARED_TYPES = {"hours": float}


# {"責務":"引数の宣言型に合うかを確かめ、型違いは ValueError にする","処理":["値が bool なら型違いとして拒否する（数値の引数でも bool は受け付けない）","宣言型が float の時は int も float も受け付ける","それ以外の宣言型は isinstance で確かめる"],"引数":{"name":"引数名（エラー文に使う）","value":"params から取り出した値（読むだけ）","expected":"宣言型（float など）"},"戻り値":{"型":"なし","内容":"型が合えば何もしない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"型が合わない時"}}
def _check_declared_type(name: str, value, expected: type) -> None:
    # bool は int の部分型なので、数値の引数としては先に拒否する
    if isinstance(value, bool):
        raise ValueError("%s の型が合いません: %s を期待しましたが bool でした" % (name, expected.__name__))
    # float の引数は int も受け付ける（数値として同じ扱い）
    accepted = (int, float) if expected is float else (expected,)
    if not isinstance(value, accepted):
        raise ValueError(
            "%s の型が合いません: %s を期待しましたが %s でした"
            % (name, expected.__name__, type(value).__name__)
        )


# {"責務":"関数の引数名と宣言型から、params の値を取り出して検査する","処理":["引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする（既定値を持つ引数は省略可）","宣言型があれば _check_declared_type で型を確かめる"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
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
        # 宣言型があれば、その型に合うかを確かめる
        expected = _DECLARED_TYPES.get(name)
        if expected is not None:
            _check_declared_type(name, value, expected)
        kwargs[name] = value
    return kwargs


# {"責務":"学習の上限時間を検査し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_train_budget_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"hours（学習の上限時間、時間）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キー（hours）が無い時、または値の型が合わない時"}}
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
