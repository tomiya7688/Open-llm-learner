# 学習データの文の字数や品質の数を数える（U3007）。文の数、総文字数、平均、最長、空の文、制御文字を含む文を数える。
# {"責務":{"module":"文の列の量を見積もるための統計を返す"},
#  "処理":["入力を検査する","各文の字数を数える","空の文と制御文字を含む文を数える"],
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"入力が文字列の列でない"}}
import unicodedata

# 制御文字の判定から除く文字（改行とタブは文の中に普通に現れるため）
KEEP_CONTROL = ("\n", "\r", "\t")


# {"責務":{"_validate_texts":"入力が文字列の列であることを確かめる"},
#  "引数":{"texts":"検査する入力"},"戻り値":[],"エラー":{"ValueError":"list か tuple でない、または要素が文字列でない"}}
def _validate_texts(texts):
    # 文字列そのものや bytes は文の列ではないので拒否する
    if not isinstance(texts, (list, tuple)):
        raise ValueError("texts は文字列の列（list か tuple）にしてください")
    for i, text in enumerate(texts):
        if not isinstance(text, str):
            raise ValueError("texts[" + str(i) + "] が文字列ではありません")


# {"責務":{"_has_control":"文に改行とタブを除く制御文字が含まれるかを調べる"},
#  "引数":{"text":"調べる文"},"戻り値":{"found":"含まれれば True"},"エラー":[]}
def _has_control(text):
    # 制御文字は Unicode の区分 Cc で判定する（改行とタブは KEEP_CONTROL で除く）
    return any(
        unicodedata.category(ch) == "Cc" and ch not in KEEP_CONTROL
        for ch in text
    )


# 文の列の文字の統計を返す（U3007）。
# {"責務":{"text_stats":"文の数、総文字数、平均、最長、空の文、制御文字を含む文を数える"},
#  "処理":["入力を検査する","各文の字数を合計し、最長と平均を求める","空白だけの文と制御文字を含む文を数える"],
#  "引数":{"texts":"文字列の列"},
#  "戻り値":{"sentences":"文の数","total_chars":"総文字数","avg_chars":"平均の文字数（小数第一位に丸めた数）","max_chars":"最長の文字数","blank_sentences":"空白だけを含む文（空の文を含む）の数","control_sentences":"制御文字（改行とタブを除く）を含む文の数"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"texts が文字列の列でない"},
#  "補足":["空の列の時、平均と最長は 0 とする","字数は str の長さ（文字数）で数える"]}
def text_stats(texts):
    _validate_texts(texts)
    n = len(texts)
    # 各文の字数を一度だけ求め、合計と最長に使う
    lengths = [len(text) for text in texts]
    total = sum(lengths)
    # 空の列では割り算をしない
    avg = round(total / n, 1) if n else 0.0
    return {
        "sentences": n,
        "total_chars": total,
        "avg_chars": avg,
        "max_chars": max(lengths) if n else 0,
        "blank_sentences": sum(1 for text in texts if text.strip() == ""),
        "control_sentences": sum(1 for text in texts if _has_control(text)),
    }
