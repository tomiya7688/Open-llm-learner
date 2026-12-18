# 判断: 純粋関数。副作用なし。


# {"責務":"計画の名前を「計画: 名前」の表示文字列にする","処理":"型を確認し、前後の空白を取り除いてから空でなければ「計画: 」を付けて返す","引数":{"title":"計画の名前（str）"},"戻り値":"「計画: 名前」の文字列（名前の前後の空白は除く）","エラー":{"TypeError":"title が str でない時","ValueError":"空白を取り除くと名前が空になる時"}}
def neo_agent_plan_title_text(title: str) -> str:
    # 型を先に確認する
    if not isinstance(title, str):
        raise TypeError("title は str で指定してください")
    # 前後の空白を取り除く
    name = title.strip()
    # 空白だけの名前は表示しない
    if name == "":
        raise ValueError("計画の名前が空白だけです")
    return f"計画: {name}"
