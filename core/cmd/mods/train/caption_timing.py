"""同時通訳の字幕の時間割り（U3312）。

標準ライブラリのみを使う純粋関数の集まり。音声の認識や翻訳は行わず、
呼び出し側が渡した訳文の時間割りだけを作る。外部通信・ファイル入出力はしない。
"""

import math


# {"責務": "総時間の検査", "処理": "bool・非数・NaN・無限大・0 以下を ValueError にする", "引数": {"total_seconds": "検査する値"}, "戻り値": "なし（検査のみ）", "エラー": "ValueError: 数でない、bool、有限でない、0 以下"}
def _check_total_seconds(total_seconds):
    # bool は int の一種だが、時間としては不正なので先に拒否する。
    if isinstance(total_seconds, bool) or not isinstance(total_seconds, (int, float)):
        raise ValueError("total_seconds は数である必要があります")
    try:
        value = float(total_seconds)
    except OverflowError:
        # 非常に大きい int は float に変換できないが、有限の数としては扱えないので拒否する。
        raise ValueError("total_seconds は有限の数である必要があります")
    if not math.isfinite(value) or value <= 0:
        raise ValueError("total_seconds は 0 より大きい有限の数である必要があります")


# {"責務": "一行の最大文字数の検査", "処理": "bool と int 以外、1 未満を ValueError にする", "引数": {"max_chars": "検査する値"}, "戻り値": "なし（検査のみ）", "エラー": "ValueError: int でない、bool、1 未満"}
def _check_max_chars(max_chars):
    # bool は int の一種だが、文字数としては不正なので先に拒否する。
    if isinstance(max_chars, bool) or not isinstance(max_chars, int):
        raise ValueError("max_chars は int である必要があります")
    if max_chars < 1:
        raise ValueError("max_chars は 1 以上である必要があります")


# {"責務": "文の列の検査", "処理": "list か tuple であること、各要素が空でない str であることを確かめる", "引数": {"sentences": "検査する値"}, "戻り値": "なし（検査のみ）", "エラー": "ValueError: str 自体、list/tuple 以外、要素が str でない、空白だけの要素"}
def _check_sentences(sentences):
    # str は文字の列なので、文の列として渡されたら拒否する。
    if not isinstance(sentences, (list, tuple)):
        raise ValueError("sentences は文字列の list か tuple である必要があります")
    for index, sentence in enumerate(sentences):
        if not isinstance(sentence, str):
            raise ValueError(f"sentences[{index}] は str である必要があります")
        if sentence.strip() == "":
            raise ValueError(f"sentences[{index}] が空または空白だけです")


# {"責務": "文を一行の幅で折る", "処理": "文字単位で max_chars ごとに区切り、各片の前後の空白を除き、空になった片は捨てる", "引数": {"text": "前後の空白を除いた一文", "max_chars": "一行の最大文字数（1 以上）"}, "戻り値": "行の str の list（各行は空でない）", "エラー": "なし（引数は呼び出し側で検査済みとする）"}
def _fold(text, max_chars):
    # 文字単位で区切る。単語の途中で切れてもよい。
    pieces = [text[i:i + max_chars] for i in range(0, len(text), max_chars)]
    # 区切りで生じた前後の空白を除き、空の行は作らない。
    return [piece.strip() for piece in pieces if piece.strip() != ""]


# {"責務": "訳文の文の列を、総時間に合わせた字幕の行の時間割りにする", "処理": "各文を前後の空白を除いて一行の最大文字数で折り、全行の文字数の比で総時間を割って各行の start と end を作る。end は小数第三位に丸め、最後の end は総時間と一致させる", "引数": {"sentences": "文字列の list か tuple（空でない str だけ）", "total_seconds": "総時間（秒、0 より大きい有限の数、bool 不可）", "max_chars": "一行の最大文字数（1 以上の int、bool 不可）"}, "戻り値": "[{\"start\": float, \"end\": float, \"text\": str}] の list。空の列なら []", "エラー": "ValueError: sentences・total_seconds・max_chars が仕様に合わない場合"}
def plan_captions(sentences, total_seconds, max_chars):
    _check_sentences(sentences)
    _check_total_seconds(total_seconds)
    _check_max_chars(max_chars)

    if len(sentences) == 0:
        return []

    total = float(total_seconds)

    # 全文を折って、行の列を作る。
    lines = []
    for sentence in sentences:
        lines.extend(_fold(sentence.strip(), max_chars))

    # 行の文字数の合計。文が空でないので 0 にはならない。
    total_chars = sum(len(line) for line in lines)

    result = []
    cumulative = 0
    previous_end = 0.0
    for line in lines:
        cumulative += len(line)
        # 累積の比で終わりの時刻を決めると、丸めの誤差が次の行に溜まらない。
        end = round(total * cumulative / total_chars, 3)
        result.append({"start": previous_end, "end": end, "text": line})
        previous_end = end

    return result
