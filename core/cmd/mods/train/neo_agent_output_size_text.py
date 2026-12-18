# 判断: 純粋関数。副作用なし。
# 手順の出力の長さを「出力 N 文字」の文にする（U9250）。空の出力は「出力なし」にする。

# {"責務":"手順の出力の文字数を表示用の文にする","処理":"空なら「出力なし」、それ以外は「出力 N 文字」の形にする","引数":"text: 手順の出力（str）","戻り値":"「出力 N 文字」または「出力なし」の str","エラー":"TypeError: str でない場合（None を含む）"}
def neo_agent_output_size_text(text: str) -> str:
    # 型を先に確認する（None も拒否する）
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 空の出力は「出力なし」、それ以外は文字数を入れる
    if text == "":
        return "出力なし"
    return f"出力 {len(text)} 文字"
