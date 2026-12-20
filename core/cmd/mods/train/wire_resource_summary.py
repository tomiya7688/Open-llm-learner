"""資源計画の要約関数 summarize_resource_plan を配信 op として呼べるようにするモジュールです。"""

from resource_summary import summarize_resource_plan

# 配信 op の名前です。OPS への登録は親が行います。
OP_NAME = "utility_resource_summary_op"

# 必須の引数名の一覧です。
_REQUIRED_KEYS = ("tier", "preset", "contract_problems")


# {"責務": "配信 op の入力 params を検査し、summarize_resource_plan の結果を {\"summary\": 文字列} で返す", "処理": "params が dict か確かめ、必須キーの有無を見る。必須キーを summarize_resource_plan に渡して要約文を包む", "引数": "params: dict。tier（str）・preset（str）・contract_problems（str の list）は必須", "戻り値": "dict。{\"summary\": 日本語 1 段落の文字列}", "副作用": "なし。params は変更しない", "エラー": "params が dict でなければ TypeError。必須キーが無ければ ValueError。値の型・区分・プリセットの誤りは summarize_resource_plan の TypeError・ValueError をそのまま伝える", "補足": "例外は握りつぶさず呼び出し元へ伝える。必須以外のキーは無視する"}
def run(params: dict) -> dict:
    # 入力が dict であることを確かめる
    if not isinstance(params, dict):
        raise TypeError(f"params は dict である必要があります: {type(params).__name__}")

    # 必須キーの有無を確かめる。不足は値の誤りとして ValueError にする
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"必須の引数がありません: {', '.join(missing)}")

    # 型と値の検査は summarize_resource_plan に任せ、その例外はそのまま伝える
    summary = summarize_resource_plan(
        params["tier"],
        params["preset"],
        params["contract_problems"],
    )
    return {"summary": summary}
