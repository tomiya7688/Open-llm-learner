# 判断: 「```」は重ならない出現数で数え、対で 1 個のコードブロックとする。出現数が奇数なら閉じ忘れとみなして ValueError にする。
FENCE = "```"


# {"責務": "文字列中のコードブロック数を日本語の一行にする", "処理": "「```」の出現数を重ならない数え方で求め、2 で割ったコードブロック数を「コードブロック N 個」の形にする", "引数": {"text": "調べる文字列（str）"}, "戻り値": "「コードブロック N 個」の形の文字列", "エラー": {"TypeError": "text が str でない", "ValueError": "「```」の出現数が奇数で、対にならない"}}
def code_fence_count_text(text: str) -> str:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 「```」の出現数を数える
    count = text.count(FENCE)
    # 奇数なら閉じていないコードブロックがあるため拒否する
    if count % 2 != 0:
        raise ValueError("「```」の数が奇数のため、コードブロックが閉じていません")
    # 対の数をコードブロック数にする
    return f"コードブロック {count // 2} 個"
