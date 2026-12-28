"""Luau・Ruby の原文の検査を操作（assist ops）として登録するモジュールです。

標準ライブラリのみを使い、script_runner.check_source を呼び出します。
実行や書き込みは行いません。
"""

from script_runner import check_source


# {"責務":"原文の検査の操作を実行する","処理":["paramsがdictか確かめる","nameとsourceの必須キーを確かめる","check_sourceで原文を検査する"],"引数":{"params":"name（実行器の名前）と source（原文）を持つdict"},"戻り値":"resultキーに検査結果（ok と problems）を入れたdict","エラー":"paramsがdictでない時はTypeError、必須キーが無い時やcheck_sourceが受け付けない型の時はValueError"}
def run_script_check(params):
    # 入力がdictでない時は型の誤りとして扱います。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください。")

    # 足りない項目を日本語で示します。
    missing = [key for key in ("name", "source") if key not in params]
    if missing:
        raise ValueError(f"必須の項目がありません: {', '.join(missing)}")

    # 検査の判定は check_source に任せます。
    result = check_source(params["name"], params["source"])
    return {"result": result}


# 操作名から実行関数への対応です。
# 補足: 呼び出し元はこの辞書だけを見て操作を選びます。
OPS = {"utility_script_check": run_script_check}
