# Neo の層構成文字列（例: "M W G"）を検査する純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 層の文字は M/W/G/S/A の 5 種だけとし、それ以外の文字は問題として報告する
# 判断: 空白で区切った語は見た目の区切りだけとみなし、層の順番は文字の並びで決める
# 判断: 最後の層（最後の語の最後の文字）が G か A でなければ問題にする
# 判断: 問題は見つかった順に全て返し、途中で止めない（利用者が一度に直せるように）
# 判断: 空文字列や空白だけの入力は、層が無いとみなして問題にする

from __future__ import annotations

ALLOWED_LAYER_CHARS = "MWGSA"
FINAL_LAYER_CHARS = "GA"


# {"責務":{"check_composition":"層構成文字列に問題が無いか確かめ、結果の辞書を返す"},
#  "処理":["layers が文字列か確かめる","空白で語に分け、語が無ければ空の問題として記録する","語ごとの文字を見て、未知の文字を問題として記録する","最後の層が G か A か確かめる","問題が 0 件の時だけ ok を True にする"],
#  "引数":{"layers":"空白区切りの層構成文字列（各語は M/W/G/S/A の文字の並び）"},
#  "戻り値":{"ok":"問題が無い時 True","problems":"見つかった問題の説明文の配列（見つかった順）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"layers が文字列でない時"},
#  "補足":["未知の文字の問題は、語の番号と文字を含めて説明する","問題の文言は日本語で書く"]}
def check_composition(layers: str) -> dict:
    # 型違いは問題として扱わず、TypeError で止める
    if not isinstance(layers, str):
        raise TypeError("layers は文字列で指定してください")

    # 問題の一覧。見つかった順に追加する
    problems = []

    # 空白で語に分ける。語が無ければ層も無い
    words = layers.split()
    if not words:
        problems.append("層構成が空です")
        return {"ok": False, "problems": problems}

    # 語ごとに、許可されていない文字を探す（語の番号は1から数える）
    for word_index, word in enumerate(words, start=1):
        for char in word:
            if char not in ALLOWED_LAYER_CHARS:
                problems.append(
                    "語 " + str(word_index) + "（" + word + "）に未知の層の文字 " + char + " があります"
                )

    # 最後の層は出力に近い層なので、G か A でなければならない
    last_char = words[-1][-1]
    if last_char not in FINAL_LAYER_CHARS:
        problems.append("最後の層 " + last_char + " は G か A である必要があります")

    return {"ok": len(problems) == 0, "problems": problems}
