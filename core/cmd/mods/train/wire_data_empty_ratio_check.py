# 空の行の割合の検査（utility_data_empty_ratio_check_op）を、呼び出し側の規格に合わせて包む薄い層。
# {"責務":{"module":"neo_data_empty_ratio_check.neo_data_empty_ratio_check を、操作の入出力の形（dict で受けて dict で返す）に合わせて呼ぶ"},
#  "処理":["params が省略されたら空の dict として扱う","params が dict でなければ TypeError にする","empty_count と total_count を params から取り出し、欠落と型違いは ValueError にする（bool は型違い、int と float を受け付ける）","neo_data_empty_ratio_check() を呼び、戻り値が dict でなければ {\"result\": 戻り値} に包む"],
#  "引数":{"OP_NAME":"操作の名前（定数）"},
#  "戻り値":{"型":"なし","内容":"モジュールは操作の名前と run を提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"run の params が dict でない時","ValueError":"必須キーが無い時、または値が数値（int か float、bool 以外）でない時"}}
from neo_data_empty_ratio_check import neo_data_empty_ratio_check

# 操作の名前（呼び出し側が操作を選ぶ時に使う固定の文字列）
OP_NAME = "utility_data_empty_ratio_check_op"

# 省略を表す印。None と区別するため、dict 以外の値（None を含む）は TypeError にする
_OMITTED = object()

# 呼び出す関数
_TARGET = neo_data_empty_ratio_check

# 数値として受け付ける引数名の一覧（int と float を受け付け、bool は除く）
_NUMERIC_SLOTS = ("empty_count", "total_count")


# {"責務":"params から数値の引数を取り出し、型を確かめる","処理":["数値の引数ごとに、params に同じ名前のキーがあるか確かめる","キーが無ければ ValueError にする","値が bool なら型違いとして ValueError にする","値が int でも float でもなければ ValueError にする"],"引数":{"params":"呼び出し側の dict。読むだけで変更しない"},"戻り値":{"型":"dict","内容":"関数へ渡す引数の dict（新しく作る）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"必須キーが無い時、または型が合わない時"}}
def _build_kwargs(params: dict) -> dict:
    # 新しい dict に詰め、params 自体は変更しない
    kwargs = {}
    for name in _NUMERIC_SLOTS:
        # キーが無い時は ValueError にする（この操作では両方が必須）
        if name not in params:
            raise ValueError("必須のキーがありません: %s" % name)
        value = params[name]
        # bool は int の部分型だが、数値の引数としては型違いにする
        if isinstance(value, bool):
            raise ValueError("%s の型が合いません: int か float を期待しましたが bool でした" % name)
        # int と float 以外（文字列・None など）は型違いにする
        if not isinstance(value, (int, float)):
            raise ValueError(
                "%s の型が合いません: int か float を期待しましたが %s でした"
                % (name, type(value).__name__)
            )
        kwargs[name] = value
    return kwargs


# {"責務":"空の行の割合を検査し、結果を dict で返す","処理":["params が省略なら空の dict とみなす","dict でなければ TypeError","_build_kwargs で引数を取り出し、neo 関数を呼ぶ","戻り値が dict でなければ {\"result\": 戻り値} に包む"],"引数":{"params":"empty_count（空の行数）と total_count（全行数）を持つ dict か省略。中身は読むだけで変更しない"},"戻り値":{"型":"dict","内容":"neo 関数の結果（ok と problems を持つ dict）"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"TypeError":"params が dict でない時、または neo 側で数値の型が合わない時（float を含む）","ValueError":"必須キーが無い時、または値の型が合わない時、または neo 側で範囲外の値の時"}}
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
