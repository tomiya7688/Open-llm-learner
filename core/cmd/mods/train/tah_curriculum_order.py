#!/usr/bin/env python3
# TAH の「易しい順の学習」（設計書 4.3）。文書の易しさを統計で測って並べ、段階ごとの添字の列を作る。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 語は空白で切り、「一語あたりの文字数」は語の文字数の平均とする（空白は文字数に含めない）
# 判断: 「文字の種類数÷文字数」の文字数は空白を含む全文字の数とする
# 判断: 語が一つも無い文書（空白だけを含む文書を含む）は難しさを測れないため ValueError とする
# 判断: 段階 k（0 始まり）の件数は ceil(件数 × (k+1) ÷ 段階数) とし、整数の計算で求める
# 判断: 易しさは小さいほど易しい。同点は元の添字の順を保つ（Python の安定ソートを使う）

# {"責務":{"_check_stat":"統計の名前が対応するものか確かめる"},
#  "引数":{"stat":"統計の名前"},
#  "戻り値":"なし（不正なら ValueError）",
#  "エラー":"stat が対応しない名前の時は ValueError",
#  "補足":["対応する名前は chars_per_word と unique_char_ratio の二つ"]}
def _check_stat(stat):
    if stat not in ("chars_per_word", "unique_char_ratio"):
        raise ValueError("stat は chars_per_word か unique_char_ratio のどちらかで指定してください")


# {"責務":{"_score":"一つの文書の統計値を計算する"},
#  "引数":{"text":"文字列の文書","stat":"統計の名前（確認済み）"},
#  "戻り値":"スコア（小さいほど易しい）の浮動小数点数",
#  "エラー":"語が一つも無い時は ValueError",
#  "補足":["chars_per_word は語の文字数の平均、unique_char_ratio は文字の種類数を文字数で割った値"]}
def _score(text, stat):
    if stat == "chars_per_word":
        # 空白で語を切り、語の文字数の平均を求める
        words = text.split()
        if not words:
            raise ValueError("語が一つも無い文書があるため難しさを測れません")
        total = 0
        for word in words:
            total += len(word)
        return total / len(words)

    # 文字の種類数を文字数で割る（空白も文字として数える）
    if len(text) == 0:
        raise ValueError("文字が一つも無い文書があるため難しさを測れません")
    return len(set(text)) / len(text)


# {"責務":{"order_by_difficulty":"文書を統計の値で易しい順に並べ、各文書のスコアを返す"},
#  "処理":["統計の名前と文書の列を確かめる","各文書のスコアを計算する","スコアの小さい順に添字を並べる（同点は元の順を保つ）"],
#  "引数":{"texts":"文字列の列（空でない）","stat":"chars_per_word（既定）か unique_char_ratio"},
#  "戻り値":{"order":"易しい順に並べた添字の列","scores":"各文書のスコアの列（texts と同じ順）"},
#  "エラー":["texts が列でない、または文字列でない要素があるときは TypeError","texts が空、stat が不正、または語や文字が無い文書があるときは ValueError"],
#  "補足":["スコアは小さいほど易しい"]}
def order_by_difficulty(texts, stat="chars_per_word"):
    if not isinstance(texts, (list, tuple)):
        raise TypeError("texts は文字列の列（list または tuple）で指定してください")
    _check_stat(stat)
    if len(texts) == 0:
        raise ValueError("texts が空です。少なくとも 1 件の文書を指定してください")

    scores = []
    for text in texts:
        if not isinstance(text, str):
            raise TypeError("texts の各要素は文字列で指定してください")
        scores.append(_score(text, stat))

    # 安定ソートにより、同じスコアの文書は元の添字の順を保つ
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    return {"order": order, "scores": scores}


# {"責務":{"stage_plan":"易しい順の添字の列から、段階ごとに使う添字の列を作る"},
#  "処理":["段階数と添字の列を確かめる","段階 k は易しい方から ceil(件数 × (k+1) ÷ 段階数) 件を取る（累積）","最後の段階は全件になる"],
#  "引数":{"order":"易しい順の添字の列（order_by_difficulty の order）","stages":"段階数（1 以上の整数）"},
#  "戻り値":{"stages":"各段階の添字の列の列（段階 1 から順に）"},
#  "エラー":["order が列でない、または要素が整数でないときは TypeError","stages が整数でない時は TypeError","order が空、または stages が 1 未満の時は ValueError"],
#  "補足":["段階が進むほど含む文書が増え、最後の段階は全件を含む"]}
def stage_plan(order, stages):
    if not isinstance(order, (list, tuple)):
        raise TypeError("order は添字の列（list または tuple）で指定してください")
    for index in order:
        if isinstance(index, bool) or not isinstance(index, int):
            raise TypeError("order の各要素は整数の添字で指定してください")
    if isinstance(stages, bool) or not isinstance(stages, int):
        raise TypeError("stages は整数で指定してください")
    if stages < 1:
        raise ValueError("stages は 1 以上の整数で指定してください")
    if len(order) == 0:
        raise ValueError("order が空です。少なくとも 1 件の添字を指定してください")

    total = len(order)
    plan = []
    for k in range(stages):
        # 件数は整数の天井除算で求める（最後の段階は必ず total になる）
        count = (total * (k + 1) + stages - 1) // stages
        plan.append(list(order[:count]))
    return {"stages": plan}
