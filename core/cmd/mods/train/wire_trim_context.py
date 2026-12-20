# 会話の発言列の予算切り詰めを、パラメータ辞書から呼べるように配線する薄い層を提供する。
# 外部への通信・ファイルの読み書きは行わない。

from chat_context_budget import trim_context

# 配線先の操作名
OP_NAME = "utility_trim_context_op"

# 必要なパラメータのキー
_REQUIRED_KEYS = ("messages", "budget_tokens")


# {"責務":{"run":"パラメータ辞書から trim_context を呼び、結果を messages キーの辞書で返す"},
#  "処理":["params が dict か確かめる","messages と budget_tokens の 2 キーが揃っているか確かめる","値を trim_context に渡して結果を得る","結果を {\"messages\": 結果} に包んで返す"],
#  "引数":{"params":"messages（古い順の発言の列）と budget_tokens（トークン予算）を持つ dict"},
#  "戻り値":{"messages":"trim_context が返した辞書（kept・dropped・total_tokens）"},
#  "副作用":"params は書き換えない。外部への通信や書き込みは行わない",
#  "エラー":"params が dict でない時は TypeError。必要なキーが無い時は ValueError。trim_context の検査エラーはそのまま伝える",
#  "補足":"trim_context は引数を書き換えないため、params の値をそのまま渡しても params は変わらない。"}
def run(params: dict) -> dict:
    # 辞書でない入力は、キーの確認ができないので型エラーにする
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必要なキーが欠けていれば、どのキーが足りないかを示して拒否する
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError(f"params に必要なキーがありません: {', '.join(missing)}")

    # 値をそのまま渡す（trim_context は引数を変更しない）
    result = trim_context(params["messages"], params["budget_tokens"])
    return {"messages": result}
