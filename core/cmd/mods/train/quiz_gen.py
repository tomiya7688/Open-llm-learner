# 小テストの作成（穴埋め・U1915）。文から語を選び、語を空欄にした問題文と答えの組を作る。seed を固定すると同じ結果になる。
# {"責務":{"module":"文章の一覧から穴埋めの問題（問題文・答え）を作る純粋な関数を置く"},
#  "処理":["空白で区切った二文字以上の語を候補にする","seed で作った Random で候補から count 個を選ぶ","選んだ語を空欄にした問題文と答えを一覧にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import random
import re

BLANK = "（　　）"  # 空欄の表示（全角の空白二つを括弧で囲む）
MIN_WORD_LEN = 2  # 候補にする語の最小の文字数
_TOKEN = re.compile(r"\S+")  # 空白で区切った語の位置を求める正規表現


# {"責務":{"_candidates":"文の一覧から、空欄にできる語の位置（文の番号・語の開始と終了）を入力の順に集める"},
#  "引数":{"sentences":"文字列の一覧"},"戻り値":{"cands":"(文の番号, 開始, 終了) の一覧"},"エラー":{"TypeError":"文が文字列でない時"}}
def _candidates(sentences):
    cands = []
    for i, sentence in enumerate(sentences):
        if not isinstance(sentence, str):
            raise TypeError("sentences の要素は文字列にしてください")
        # 語の位置を順に見て、二文字以上の語だけを候補にする
        for m in _TOKEN.finditer(sentence):
            if len(m.group()) >= MIN_WORD_LEN:
                cands.append((i, m.start(), m.end()))
    return cands


# {"責務":{"make_blanks":"文章の一覧から穴埋めの小テストを作る。同じ seed と入力なら同じ結果になる"},
#  "引数":{"sentences":"文字列の一覧（空の一覧も可）","seed":"乱数の種（整数など）","count":"作る問題の数の上限"},
#  "戻り値":{"quiz":"{question, answer} の一覧。question は語を空欄（BLANK）にした文、answer は空欄の語。count を超えず、候補が無ければ空の一覧"},
#  "エラー":{"TypeError":"sentences の要素が文字列でない時"},
#  "副作用":{"ファイル":"なし（乱数は Random(seed) のインスタンスだけを使う）"},
#  "補足":["count が 0 以下の時は空の一覧を返す","候補は空白で区切った二文字以上の語に限る（記号だけの語も含む）"]}
def make_blanks(sentences, seed, count):
    # 上限が 1 未満なら問題は作らない
    if count < 1:
        return []
    cands = _candidates(sentences)
    if not cands:
        return []
    # 全体の候補から一様に選ぶ（同じ seed なら同じ選び方になる）
    rng = random.Random(seed)
    chosen = rng.sample(cands, min(count, len(cands)))
    quiz = []
    for i, start, end in chosen:
        sentence = sentences[i]
        answer = sentence[start:end]
        # 選んだ語の位置だけを空欄にし、他の部分は元のまま残す
        question = sentence[:start] + BLANK + sentence[end:]
        quiz.append({"question": question, "answer": answer})
    return quiz
