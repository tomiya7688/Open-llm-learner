# 判断: 純粋関数。副作用なし。
# 処理は空文字の確認と文字列の連結だけで、空白の扱いは仕様どおり空文字のみを対象にする。


# {"責務": "終了記号を表示用の一行にする", "処理": "空文字でない記号の前に「終了記号: 」を付ける", "引数": {"eos": "終了記号（str）。空文字でないこと"}, "戻り値": "「終了記号: 記号」の形の文字列（str）", "エラー": {"TypeError": "eos が str でない", "ValueError": "eos が空文字"}}
def eos_text(eos: str) -> str:
    # 型を先に確認する（bool などの非 str は受け付けない）
    if not isinstance(eos, str):
        raise TypeError("eos は str で指定してください")
    # 空の終了記号は表示できないため拒否する
    if eos == "":
        raise ValueError("eos は空文字にできません")
    return f"終了記号: {eos}"
