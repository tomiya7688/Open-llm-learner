# 判断: 語彙数は 1 以上 200000 以下の int とし、その範囲の両端を含む。範囲外は problems に一件入れる。
"""語彙数 vocab が仕様の範囲にあるかを検査するモジュール。外部接続・ファイル書き込み・GUI は行わない。"""

# 語彙数の下限と上限（両端を含む）
MIN_VOCAB = 1
MAX_VOCAB = 200000


# {"責務": "語彙数が仕様の範囲にあるかを検査する", "処理": "型を検査したあと、値が 1 以上 200000 以下かを確かめ、範囲外なら問題文を入れる", "引数": "vocab: 語彙数（int）", "戻り値": "キー ok（bool）と problems（問題文の list）を持つ dict", "エラー": "vocab が bool または int 以外の場合は TypeError。範囲外は例外にせず problems に入れる"}
def check_vocab(vocab: int) -> dict:
    # bool は整数として扱わず、int 以外は拒否する
    if isinstance(vocab, bool) or not isinstance(vocab, int):
        raise TypeError("vocab は int で指定してください")

    problems = []

    # 範囲外かどうかを確かめる
    if vocab < MIN_VOCAB or vocab > MAX_VOCAB:
        problems.append(f"vocab は {MIN_VOCAB} 以上 {MAX_VOCAB} 以下にしてください: {vocab}")

    return {"ok": len(problems) == 0, "problems": problems}
