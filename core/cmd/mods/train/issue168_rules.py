"""Issue #168: 単純操作中心の言語処理を行うローカルのルールモデル。

標準ライブラリのみを使う純粋関数群である。外部状態や I/O は持たない。
不正な形式は ValueError で拒否する。
"""


# {"責務":"トークン列の形式を検査する","処理":["値がリストまたはタプルか確かめる","各要素が str か確かめる"],"引数":{"value":"検査対象の値","name":"エラー文に出す引数名"},"戻り値":"なし","エラー":"形式が不正なら ValueError"}
def _check_token_list(value, name):
    # 検査は内部用の補助関数であり、公開 API の入口で必ず呼ぶ。
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{name} は list または tuple で指定してください。")
    for index, item in enumerate(value):
        if not isinstance(item, str):
            raise ValueError(f"{name}[{index}] は str で指定してください。")


# {"責務":"幅や半径の整数値を検査する","処理":["bool を拒否する","int かつ 1 以上か確かめる"],"引数":{"value":"検査対象の値","name":"エラー文に出す引数名"},"戻り値":"なし","エラー":"int でない、bool、または 1 未満なら ValueError"}
def _check_positive_int(value, name):
    # bool は int の下位型なので、先に除外しないと True が 1 として通ってしまう。
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください。")
    if value < 1:
        raise ValueError(f"{name} は 1 以上で指定してください。")


# {"責務":"トークン列に置換規則を先頭から順に適用する","処理":["規則の形式を全件検査する","規則を順に取り出す","一致するトークンを置換語に置き換える"],"引数":{"tokens":"置換対象のトークン列","rules":"(パターン, 置換語) の2要素対のリスト"},"戻り値":"置換後の新しいトークン列 (list[str])","エラー":"tokens や rules の形式が不正なら ValueError"}
def apply_rules(tokens, rules):
    _check_token_list(tokens, "tokens")
    if not isinstance(rules, (list, tuple)):
        raise ValueError("rules は list または tuple で指定してください。")
    # 途中で失敗すると一部だけ適用された結果になるため、先に全規則を検査する。
    normalized = []
    for index, rule in enumerate(rules):
        if not isinstance(rule, (list, tuple)) or len(rule) != 2:
            raise ValueError(f"rules[{index}] は2要素の対で指定してください。")
        pattern, replacement = rule
        if not isinstance(pattern, str) or not isinstance(replacement, str):
            raise ValueError(f"rules[{index}] の要素は str で指定してください。")
        normalized.append((pattern, replacement))
    # 入力を破壊しないよう新しいリストを作って規則を順に適用する。
    result = list(tokens)
    for pattern, replacement in normalized:
        result = [replacement if token == pattern else token for token in result]
    return result


# {"責務":"連続する窓がパターンと一致する開始位置を列挙する","処理":["引数の形式を検査する","開始位置を先頭から走査する","窓の中身がパターンと一致する位置を集める"],"引数":{"tokens":"検索対象のトークン列","pattern":"探すトークンの列 (長さは width と同じ)","width":"窓の幅 (1 以上の整数)"},"戻り値":"一致した開始位置のリスト (昇順、見つからなければ空リスト)","エラー":"形式が不正、または len(pattern) と width が違えば ValueError"}
def window_match(tokens, pattern, width):
    _check_token_list(tokens, "tokens")
    _check_positive_int(width, "width")
    _check_token_list(pattern, "pattern")
    if len(pattern) != width:
        raise ValueError("pattern の長さは width と一致させてください。")
    items = list(tokens)
    target = list(pattern)
    # 窓が末尾からはみ出す位置は調べない。トークン数が width 未満なら範囲は空になる。
    last_start = len(items) - width
    return [start for start in range(last_start + 1) if items[start:start + width] == target]


# {"責務":"各トークンの近傍トークン出現数を半径内で数える","処理":["引数を検査する","各位置について距離 radius 以内の近傍を数える","トークンごとの辞書に加算する"],"引数":{"tokens":"対象のトークン列","radius":"近傍とみなす距離 (1 以上の整数)"},"戻り値":"トークン から 近傍トークン別の出現数 への辞書 (dict[str, dict[str, int]])","エラー":"tokens の形式が不正、または radius が 1 未満なら ValueError"}
def local_context_counts(tokens, radius):
    _check_token_list(tokens, "tokens")
    _check_positive_int(radius, "radius")
    items = list(tokens)
    counts = {}
    for i, token in enumerate(items):
        # 近傍がないトークンも空の辞書として登録する (単独トークンの扱いを明確にするため)。
        bucket = counts.setdefault(token, {})
        low = max(0, i - radius)
        high = min(len(items) - 1, i + radius)
        for j in range(low, high + 1):
            if j == i:
                continue
            neighbor = items[j]
            bucket[neighbor] = bucket.get(neighbor, 0) + 1
    return counts


# {"責務":"指定トークンの次に最も多い近傍を返す","処理":["引数の形式を検査する","トークンが辞書にない時は None を返す","出現数の多い順、同数なら語の辞書順で先頭を選ぶ"],"引数":{"counts":"local_context_counts の戻り値","token":"次の語を知りたいトークン"},"戻り値":"最も多い近傍トークン、該当がなければ None","エラー":"counts が dict でない、または token が str でなければ ValueError"}
def most_likely_next(counts, token):
    if not isinstance(counts, dict):
        raise ValueError("counts は dict で指定してください。")
    if not isinstance(token, str):
        raise ValueError("token は str で指定してください。")
    if token not in counts:
        return None
    neighbors = counts[token]
    if not neighbors:
        return None
    # 出現数は降順、同数は語の昇順にして結果を決定的にする。
    best_word, _best_count = min(neighbors.items(), key=lambda item: (-item[1], item[0]))
    return best_word
