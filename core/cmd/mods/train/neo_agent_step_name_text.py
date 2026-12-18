# 判断: 純粋関数。副作用なし。


# {"責務":"実行の手順名を「手順: 名前」の表示文字列にする","処理":"str 型を確認し、空または空白だけの名前を拒否してから「手順: 名前」を作る","引数":{"name":"手順名（str、空でなく空白だけでもない）"},"戻り値":"「手順: 名前」の形の文字列（str）","エラー":{"TypeError":"引数が str でない（bool を含む）","ValueError":"手順名が空、または空白だけ"}}
def neo_agent_step_name_text(name: str) -> str:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 空または空白だけの名前は表示させない
    if name.strip() == "":
        raise ValueError("name は空でない文字列で指定してください")
    return "手順: " + name
