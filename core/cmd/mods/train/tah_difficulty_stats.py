#!/usr/bin/env python3
# TAH の文書の難しさを、統計で一つだけ測る関数（設計書 4.3）。tah_curriculum_order に依存せず単独で動く。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 既定の測り方は chars_per_word（語の文字数の平均）とし、設計書の既定（統計・軽い）に合わせる
# 判断: 語は空白で切り、文字の種類数の比の文字数は空白を含む全文字の数とする（tah_curriculum_order と同じ定義）
# 判断: 空文字列と空白だけの文字列は ValueError とする（語も文字も測れないため）
# 判断: 小さい値ほど易しい

# {"責務":{"_ratio_chars_per_word":"語の文字数の平均を計算する"},
#  "引数":{"text":"空でない文字列"},
#  "戻り値":"語の文字数の平均（浮動小数点数）",
#  "エラー":"語が一つも無い時は ValueError",
#  "補足":["空白で語を切り、語ごとの文字数を平均する"]}
def _ratio_chars_per_word(text):
    words = text.split()
    if not words:
        raise ValueError("語が無いため難しさを測れません")
    total = 0
    for word in words:
        total += len(word)
    return total / len(words)


# {"責務":{"_ratio_unique_char_ratio":"文字の種類数を文字数で割った値を計算する"},
#  "引数":{"text":"空でない文字列"},
#  "戻り値":"文字の種類数÷文字数（浮動小数点数）",
#  "エラー":"文字が無い時は ValueError",
#  "補足":["空白も文字として数える"]}
def _ratio_unique_char_ratio(text):
    if len(text) == 0:
        raise ValueError("文字が無いため難しさを測れません")
    return len(set(text)) / len(text)


# {"責務":{"difficulty":"一つの文書の難しさを、選んだ統計で測る"},
#  "処理":["測り方の名前が対応するか確かめる","文字列か、空でないかを確かめる","選んだ測り方で値を計算する"],
#  "引数":{"text":"難しさを測る文字列（空でないこと）","method":"chars_per_word（既定）か unique_char_ratio"},
#  "戻り値":{"score":"難しさの値（小さいほど易しい）","method":"使った測り方の名前"},
#  "エラー":["text が文字列でない時は TypeError","method が対応しない名前、text が空または空白だけの時は ValueError"],
#  "副作用":"なし",
#  "補足":["tah_curriculum_order.order_by_difficulty と同じ定義の値を返す"]}
def difficulty(text, method="chars_per_word"):
    if method not in ("chars_per_word", "unique_char_ratio"):
        raise ValueError("method は chars_per_word か unique_char_ratio のどちらかで指定してください")
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text.strip() == "":
        raise ValueError("text が空です。文字を含む文字列を指定してください")

    if method == "chars_per_word":
        score = _ratio_chars_per_word(text)
    else:
        score = _ratio_unique_char_ratio(text)
    return {"score": score, "method": method}
