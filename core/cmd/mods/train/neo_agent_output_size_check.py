# 判断: 純粋関数。副作用なし。
# 手順の出力の長さが上限（8000 文字）以下かを判定する（U9249）。超えた時だけ問題を入れる。

# 出力の文字数の上限
_OUTPUT_LIMIT = 8000


# {"責務":"手順の出力の長さが上限以下かを判定する","処理":"文字数が 8000 以下なら ok、超えたら「出力が長すぎる」を問題に入れて返す","引数":"text: 手順の出力（str）","戻り値":"{\"ok\": bool, \"problems\": [str]} の辞書","エラー":"TypeError: str でない場合（None を含む）"}
def neo_agent_output_size_check(text: str) -> dict:
    # 型を先に確認する（None も拒否する）
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 上限以下なら ok、超えたら長すぎることを問題として返す
    if len(text) <= _OUTPUT_LIMIT:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["出力が長すぎる"]}
