"""2 つの学習実行の比較を行う純粋関数 compare_runs を配信 op として呼べるようにするモジュールです。"""

from run_compare import compare_runs

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_run_compare_op"

# 必須の引数名の一覧です。compare_runs の引数と同じ 4 つです。
_REQUIRED_KEYS = ("a", "b", "metric", "lower_is_better")


# {"責務": "配信 op の入力 params を検査し、compare_runs の結果を {\"result\": 一文} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。必須キーを compare_runs に渡し、戻り値の一文を dict に包む", "引数": "params: dict。a（dict）・b（dict）・metric（str）・lower_is_better（bool）はすべて必須", "戻り値": "dict。{\"result\": 比較結果の日本語一文（str）}", "フィールド": "なし", "副作用": "なし。params は変更しない", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。a・b・指標の値の誤りは compare_runs の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。値の型の検査は compare_runs に任せる"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 検査は compare_runs に任せ、その例外はそのまま伝える
    result = compare_runs(
        params["a"],
        params["b"],
        params["metric"],
        params["lower_is_better"],
    )
    return {"result": result}
