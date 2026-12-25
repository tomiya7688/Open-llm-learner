"""Issue #168 追補: 規則の衝突の検出、規則の循環の検出、距離による近傍の重み付け。

標準ライブラリのみを使う純粋関数群である。外部状態や I/O は持たない。
規則は issue168_rules.py と同じ (パターン, 置換語) の 2 要素対で表す。
不正な形式は ValueError で拒否する。
"""


# {"責務":"規則の並びが (パターン, 置換語) の対として正しいか検査する","処理":["値がリストまたはタプルか確かめる","各要素が 2 要素の対か確かめる","両方の要素が str か確かめる"],"引数":{"rules":"検査対象の規則の並び"},"戻り値":"なし","エラー":"形式が不正なら ValueError"}
def _check_rules(rules):
    # 検査は公開関数の入口で必ず一度だけ行い、途中で失敗する結果を残さない。
    if not isinstance(rules, (list, tuple)):
        raise ValueError("rules は list または tuple で指定してください。")
    for index, rule in enumerate(rules):
        if not isinstance(rule, (list, tuple)) or len(rule) != 2:
            raise ValueError(f"rules[{index}] は2要素の対で指定してください。")
        pattern, replacement = rule
        if not isinstance(pattern, str) or not isinstance(replacement, str):
            raise ValueError(f"rules[{index}] の要素は str で指定してください。")


# {"責務":"同じパターンで置換語が異なる規則の組を列挙する","処理":["規則の形式を検査する","全ての組 (i<j) を比べる","パターンが同じで置換語が違う組を集める"],"引数":{"rules":"(パターン, 置換語) の対の並び"},"戻り値":"[{\"i\": 小さい番号, \"j\": 大きい番号, \"reason\": 説明文}] の list","エラー":"rules の形式が不正なら ValueError"}
def find_conflicts(rules):
    _check_rules(rules)
    conflicts = []
    for i in range(len(rules)):
        for j in range(i + 1, len(rules)):
            pattern_i, replacement_i = rules[i]
            pattern_j, replacement_j = rules[j]
            # 同じ置換語どうしは矛盾しないので衝突とみなさない。
            if pattern_i == pattern_j and replacement_i != replacement_j:
                reason = (
                    f"パターン '{pattern_i}' が規則 {i} では '{replacement_i}'、"
                    f"規則 {j} では '{replacement_j}' に置換されます。"
                )
                conflicts.append({"i": i, "j": j, "reason": reason})
    return conflicts


# {"責務":"規則の出力が別の規則のパターンになる循環を列挙する","処理":["規則の形式を検査する","辺 i→j (規則 i の置換語が規則 j のパターンに等しい) を作る","始点を小さい番号から順に深さ優先で探し、始点より大きい番号だけを通る循環を集める"],"引数":{"rules":"(パターン, 置換語) の対の並び"},"戻り値":"循環のリスト。各循環は規則番号の list で、最小の番号から始まる (重複なし)","エラー":"rules の形式が不正なら ValueError"}
def find_cycles(rules):
    _check_rules(rules)
    count = len(rules)
    # 辺の表: 規則 i の置換語が規則 j のパターンと等しいとき i→j の辺を張る。
    successors = [
        [j for j in range(count) if rules[i][1] == rules[j][0]]
        for i in range(count)
    ]
    cycles = []
    for start in range(count):
        # 始点より小さい番号を通らないことで、同じ循環を一度だけ数える。
        _collect_cycles(start, start, [start], successors, cycles)
    return cycles


# {"責務":"始点から深さ優先で辿り、始点に戻る経路を循環として記録する","処理":["現在の節点の後続を順に見る","後続が始点なら経路を循環として記録する","始点より大きく未訪問の後続だけを経路に加えて再帰する"],"引数":{"start":"循環の始点の規則番号","node":"現在の規則番号","path":"始点から現在までの規則番号の経路","successors":"辺の表 (各規則の後続番号の list)","cycles":"見つけた循環を追記するリスト"},"戻り値":"なし (cycles に追記する)","エラー":"なし"}
def _collect_cycles(start, node, path, successors, cycles):
    for nxt in successors[node]:
        # 始点へ戻ったので、経路全体が一つの循環になる。
        if nxt == start:
            cycles.append(list(path))
        # 始点より小さい番号は別の始点で扱われるので、ここでは通らない。
        elif nxt > start and nxt not in path:
            path.append(nxt)
            _collect_cycles(start, nxt, path, successors, cycles)
            path.pop()


# {"責務":"距離付きの近傍から距離の逆数による重みを作る","処理":["入力の並びと各要素の形式を検査する","重み 1/(1+d) を計算する","同じキーが繰り返されたら重みを加算する"],"引数":{"distances":"(近傍のキー, 距離 d) の対の並び。d は bool でない 0 以上の int"},"戻り値":"{近傍のキー: 重みの合計 (float)} の dict","エラー":"distances の形式が不正、d が負、または d が int でなければ ValueError"}
def weighted_neighbors(distances):
    if not isinstance(distances, (list, tuple)):
        raise ValueError("distances は list または tuple で指定してください。")
    weights = {}
    for index, item in enumerate(distances):
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError(f"distances[{index}] は (近傍, 距離) の2要素で指定してください。")
        key, d = item
        if not isinstance(key, str):
            raise ValueError(f"distances[{index}] の近傍は str で指定してください。")
        # bool は int の下位型なので、先に除外しないと True が 1 として通ってしまう。
        if isinstance(d, bool) or not isinstance(d, int):
            raise ValueError(f"distances[{index}] の距離は整数で指定してください。")
        if d < 0:
            raise ValueError(f"distances[{index}] の距離は 0 以上で指定してください。")
        # 距離 0 (同じ位置) でも割れるように 1 + d で割る。
        weight = 1.0 / (1 + d)
        # 同じ近傍が複数の位置に現れた時は、重みを合計して一つの値にまとめる。
        weights[key] = weights.get(key, 0.0) + weight
    return weights
