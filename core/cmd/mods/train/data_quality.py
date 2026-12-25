"""学習データの品質を確かめる純粋関数群（標準ライブラリのみ）。

Issue #145 の対象である、評価データとの重なり（汚染）の検出、完全一致の重複の数え上げと除去、
文字数の統計を提供する。外部への通信や実データの読み込みは行わない。
"""


# {"責務":"n の値が正しいかを確かめる","処理":["boolでないことを確かめる","intであることを確かめる","1以上であることを確かめる"],"引数":{"n":"確かめる値"},"戻り値":"なし（不正なら例外）","エラー":"1未満・非整数・bool の場合 ValueError"}
def _validate_n(n):
    # bool は int の部分類なので、先に除外する
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("n は整数である必要があります")
    if n < 1:
        raise ValueError("n は 1 以上である必要があります")


# {"責務":"文字列の list であることを確かめる","処理":["listであることを確かめる","全要素がstrであることを確かめる"],"引数":{"texts":"確かめる値"},"戻り値":"なし（不正なら例外）","エラー":"list でない、または str でない要素がある場合 TypeError"}
def _check_str_list(texts):
    if not isinstance(texts, list):
        raise TypeError("texts は list である必要があります")
    for item in texts:
        if not isinstance(item, str):
            raise TypeError("texts の要素は str である必要があります")


# {"責務":"文字列から文字n-gramの集合を作る","処理":["text が str であることを確かめる","n の値を確かめる","長さが n 未満なら空集合を返す","n 文字ずつの部分文字列を集合に入れる"],"引数":{"text":"対象の文字列","n":"n-gram の長さ（1以上の整数、bool 不可）"},"戻り値":"n-gram の集合（set[str]）","エラー":"text が str でない場合 TypeError、n が不正な場合 ValueError"}
def ngrams(text, n):
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")
    _validate_n(n)
    if len(text) < n:
        return set()
    return {text[i:i + n] for i in range(len(text) - n + 1)}


# {"責務":"評価データのうち学習データと文字n-gramを共有するものの割合（汚染率）を求める","処理":["train_texts と eval_texts の型を確かめる","eval_texts が空でないことを確かめる","学習データ全体の n-gram 集合を作る","評価データの各文が学習側の n-gram を1つでも含むかを数える","含んだ件数を評価データの件数で割る"],"引数":{"train_texts":"学習データの文字列 list","eval_texts":"評価データの文字列 list（1件以上）","n":"n-gram の長さ（既定値 8）"},"戻り値":"0.0 以上 1.0 以下の割合（float）","エラー":"型が不正な場合 TypeError、eval_texts が空・n が不正な場合 ValueError"}
def contamination_ratio(train_texts, eval_texts, n=8):
    _check_str_list(train_texts)
    _check_str_list(eval_texts)
    if len(eval_texts) == 0:
        raise ValueError("eval_texts が空です。評価データを1件以上指定してください")
    _validate_n(n)
    # 学習側の n-gram を一度だけ集めて、評価側の各文と照合する
    train_grams = set()
    for text in train_texts:
        train_grams |= ngrams(text, n)
    hit = 0
    for text in eval_texts:
        if ngrams(text, n) & train_grams:
            hit += 1
    return hit / len(eval_texts)


# {"責務":"完全一致（前後の空白を除いた後）の重複件数を数える","処理":["texts の型を確かめる","strip() した文字列を順に見る","既に見た文字列なら重複件数を1増やす"],"引数":{"texts":"文字列 list"},"戻り値":"最初の出現より後ろにある重複の件数（int）","エラー":"texts が list でない、または要素が str でない場合 TypeError"}
def exact_duplicate_count(texts):
    _check_str_list(texts)
    seen = set()
    count = 0
    for text in texts:
        key = text.strip()
        if key in seen:
            count += 1
        else:
            seen.add(key)
    return count


# {"責務":"完全一致の重複を取り除き、最初の出現だけを残す","処理":["texts の型を確かめる","strip() した文字列で既出かを判定する","初めて出た文は元の文字列のまま順序を保って残す"],"引数":{"texts":"文字列 list"},"戻り値":"重複を除いた文字列 list（元の順序、元の文字列のまま）","エラー":"texts が list でない、または要素が str でない場合 TypeError"}
def dedupe(texts):
    _check_str_list(texts)
    seen = set()
    kept = []
    for text in texts:
        key = text.strip()
        if key not in seen:
            seen.add(key)
            kept.append(text)
    return kept


# {"責務":"文字列の文字数（最小・最大・平均）を求める","処理":["texts の型を確かめる","空でないことを確かめる","各文の len() を集める","最小・最大・平均を計算する"],"引数":{"texts":"文字列 list（1件以上）"},"戻り値":"キー min・max・mean を持つ dict（mean は float）","エラー":"texts が list でない・要素が str でない場合 TypeError、空の場合 ValueError"}
def length_stats(texts):
    _check_str_list(texts)
    if len(texts) == 0:
        raise ValueError("texts が空です。1件以上指定してください")
    lengths = [len(text) for text in texts]
    return {
        "min": min(lengths),
        "max": max(lengths),
        "mean": sum(lengths) / len(lengths),
    }
