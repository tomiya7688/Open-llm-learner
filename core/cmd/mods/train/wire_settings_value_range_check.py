# 設定値が下限と上限の間（両端含む）かの検査結果（ok と problems）を返す操作（utility_settings_value_range_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_settings_value_range_check.neo_settings_value_range_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","value・low・high を params から取り出し、欠落と型違い（float 以外、bool を含む）は ValueError にする","neo_settings_value_range_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値の型が float でない時（bool を含む）、または neo 側の検査で下限と上限の矛盾が見つかった時"}}
from neo_settings_value_range_check import neo_settings_value_range_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_settings_value_range_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数。neo 側は型ヒントを持たないため、引数の型はここで明示する
_TARGET = neo_settings_value_range_check

# 引数名と期待する型の対応。neo 側の関数が受け取る数値の枠（すべて float）
_SLOT_TYPES = {"value": float, "low": float, "high": float}


# {"責務":"params から value・low・high を取り出し、型を確かめて neo へ渡す引数の dict を作る","処理":["_SLOT_TYPES の各名前について、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","値が bool なら型違いとして ValueError にする","値が float でなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が float でない時（bool を含む）"}}
def _build_kwargs(params: dict) -> dict:
    kwargs = {}
    for name, expected in _SLOT_TYPES.items():
        # キーが無い時は ValueError にする（この操作の引数はすべて必須）
        if name not in params:
            raise ValueError("必須のキーがありません: %s" % name)
        value = params[name]
        # bool は int の部分型だが、数値の枠としては型違いにする
        if isinstance(value, bool):
            raise ValueError("%s の型が合いません: float を期待しましたが bool でした" % name)
        if not isinstance(value, expected):
            raise ValueError(
                "%s の型が合いません: %s を期待しましたが %s でした"
                % (name, expected.__name__, type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"設定値の範囲検査を実行し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo_settings_value_range_check() を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"value・low・high の float を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時","ValueError":"必須キーが無い時、または値の型が float でない時、または neo 側の検査で下限が上限より大きい時や NaN が指定された時"}}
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
