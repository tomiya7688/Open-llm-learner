"""書き出し計画の操作（assist ops）を登録するモジュールです。

標準ライブラリのみを使い、export_plan.plan_export を呼び出します。
変換やファイル書き込みは行いません。
"""

from export_plan import plan_export


# {"責務":"書き出し計画の操作を実行する","処理":["paramsがdictか確認する","source・target・quantの必須キーを確認する","plan_exportで計画を立てる"],"引数":{"params":"source・target・quantを持つdict"},"戻り値":"planキーに計画のdictを入れたdict","エラー":"paramsがdictでない時にTypeError、必須キーが無い時にValueError"}
def run_export_plan(params):
    # 入力がdictでない時は型の誤りとして扱います。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください。")

    # 必要な項目が揃っているかを確認し、足りない項目を日本語で示します。
    missing = [key for key in ("source", "target", "quant") if key not in params]
    if missing:
        raise ValueError(f"必須の項目がありません: {', '.join(missing)}")

    # 対応表による判定は plan_export に任せます。
    plan = plan_export(params["source"], params["target"], params["quant"])
    return {"plan": plan}


# 操作名から実行関数への対応です。
# 補足: 呼び出し元はこの辞書だけを見て操作を選びます。
OPS = {"utility_export_plan": run_export_plan}
