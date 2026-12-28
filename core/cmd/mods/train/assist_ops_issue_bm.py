# ComfyUI ワークフローの検査（Issue #37）を、要求の op として呼べるようにする入口。標準ライブラリだけを使い、ComfyUI サーバーには接続しない。
import comfy_workflow


# {"責務":"ComfyUI ワークフローの検査要求を確かめ、comfy_workflow.check_workflow に渡して結果を返す","処理":["params が辞書かを確かめる","workflow が必ずあることを確かめる","comfy_workflow.check_workflow を呼ぶ","戻り値を result の辞書に入れて返す"],"引数":{"params":"要求の辞書。workflow（ComfyUI API形式のワークフロー辞書）を持つ"},"戻り値":"辞書 {\"result\": check_workflow の戻り値}","副作用":"なし。ワークフローを実行せず、サーバーにも接続しない","エラー":"params が辞書でない時は TypeError、workflow の欠落は ValueError（日本語）。ワークフローの型の誤りは check_workflow の ValueError をそのまま返す"}
def run_comfy_check(params):
    if not isinstance(params, dict):
        raise TypeError("要求は辞書で指定してください")
    # 必須の項目が揃っているかを先に確かめる
    if "workflow" not in params:
        raise ValueError("workflow が必要です")
    result = comfy_workflow.check_workflow(params["workflow"])
    return {"result": result}


# 利用者の操作名（utility_comfy_check）から、処理の関数へ対応づける表。
OPS = {"utility_comfy_check": run_comfy_check}
