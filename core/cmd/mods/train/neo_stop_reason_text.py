# 判断: 未知の停止理由（空文字や大文字の "EOS" を含む）は例外にせず「不明」と返す。None や str 以外は TypeError とする。

# 停止理由の値と表示の対応表（生成結果の終わり方ごとに 1 つずつ）
STOP_REASON_TEXTS = {
    "eos": "終了記号で停止",
    "length": "上限で停止",
    "stop": "停止文字列で停止",
}
UNKNOWN_TEXT = "不明"


# {"責務": "生成の停止理由を日本語の表示に変換する", "処理": "reason が str かを確認し、対応表に完全一致すれば表示文を返す。一致しなければ「不明」を返す", "引数": {"reason": "停止理由の文字列（eos・length・stop のいずれか）。str であること"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "reason が str でない（None を含む）"}}
def stop_reason_text(reason: str) -> str:
    # 型を先に確認する。None を「不明」として黙って扱うと、呼び出し側の不具合を隠してしまう
    if not isinstance(reason, str):
        raise TypeError("reason は str で指定してください")
    # 対応表は完全一致で引く。大文字化や空白の除去はせず、表にない値は全て「不明」にする
    # 新しい停止理由が増えても例外にせず表示できるよう、未知の値は ValueError にしない
    return STOP_REASON_TEXTS.get(reason, UNKNOWN_TEXT)
