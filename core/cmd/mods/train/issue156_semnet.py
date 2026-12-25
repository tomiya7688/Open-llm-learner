"""Issue #156 の意味ネットワーク統合の純粋関数群（標準ライブラリのみ）。

ネットワークは {"concepts": [概念名, ...], "links": [[a, 関係, b], ...]} の dict で表す。
外部I/Oや学習は行わず、入力から結果を計算するだけである。
"""

from __future__ import annotations


# {"責務":"ネットワークの問題点を日本語で列挙する","処理":["dict であることを確認する","concepts が list で文字列だけか確認する","links の各要素が3要素で関係が空でないか確認する","リンクの両端が concepts に存在するか確認する"],"引数":{"net":"検証対象のネットワーク dict"},"戻り値":"問題の説明（日本語）の list。問題が無ければ空 list","エラー":"例外は送出せず、問題を戻り値で返す"}
def validate_net(net):
    # dict 以外は構造を調べられないので、それだけを報告して終える
    if not isinstance(net, dict):
        return ["ネットワークは dict である必要があります。"]
    problems = []
    concepts = net.get("concepts")
    links = net.get("links")
    if not isinstance(concepts, list):
        problems.append("concepts は list である必要があります。")
        concepts = []
    if not isinstance(links, list):
        problems.append("links は list である必要があります。")
        return problems
    # 概念名は文字列だけを既知の概念として扱う
    known = set()
    for concept in concepts:
        if isinstance(concept, str):
            known.add(concept)
        else:
            problems.append(f"概念名は文字列である必要があります: {concept!r}")
    for index, link in enumerate(links):
        # 各リンクは [a, 関係, b] の3要素である必要がある
        if not isinstance(link, (list, tuple)) or len(link) != 3:
            problems.append(f"links[{index}] は [a, 関係, b] の3要素である必要があります。")
            continue
        a, relation, b = link
        if not isinstance(relation, str) or not relation.strip():
            problems.append(f"links[{index}] の関係は空でない文字列である必要があります。")
        for side_name, side in (("a", a), ("b", b)):
            # 両端は既知の概念でなければならない（未知の概念を指すリンクは不正）
            if not isinstance(side, str) or side not in known:
                problems.append(f"links[{index}] の概念 {side_name} が concepts にありません: {side!r}")
    return problems


# {"責務":"検証済みネットワークの隣接集合を作る","処理":["各リンクの両端を互いの隣接に登録する","リンクの無い概念も空の隣接集合で登録する"],"引数":{"net":"validate_net で問題が無いと確認済みのネットワーク dict"},"戻り値":"概念名から隣接概念名の集合への dict","エラー":"なし（入力の検証は呼び出し側で済ませる前提）"}
def _build_adjacency(net):
    # 孤立した概念も空集合として登録し、後段で存在確認に使えるようにする
    adjacency = {concept: set() for concept in net["concepts"]}
    for link in net["links"]:
        a, _relation, b = link
        # 方向を区別せず、両方向に隣接を登録する
        adjacency.setdefault(a, set()).add(b)
        adjacency.setdefault(b, set()).add(a)
    return adjacency


# {"責務":"2概念の関連の強さを 1.0・0.5・0.0 のいずれかで返す","処理":["ネットワークを検証し、問題があれば例外にする","直接リンク（どちら向きでも）があれば 1.0 を返す","共通の隣接概念が一つでもあれば 0.5 を返す","それ以外は 0.0 を返す"],"引数":{"net":"意味ネットワーク dict","a":"比較する一方の概念名","b":"比較するもう一方の概念名"},"戻り値":"関連の強さ（1.0・0.5・0.0 のいずれか）","エラー":"ネットワークが不正な時は ValueError"}
def link_score(net, a, b):
    problems = validate_net(net)
    if problems:
        raise ValueError("ネットワークが不正です: " + "; ".join(problems))
    adjacency = _build_adjacency(net)
    neighbors_a = adjacency.get(a, set())
    neighbors_b = adjacency.get(b, set())
    # 直接リンクは向きを問わない（隣接は両方向に登録済み）
    if b in neighbors_a:
        return 1.0
    # 直接は繋がらないが、共通の隣接概念があれば中程度の関連とみなす
    if neighbors_a & neighbors_b:
        return 0.5
    return 0.0


# {"責務":"起点から減衰付きで活性を広げ、概念ごとの活性を返す","処理":["ネットワークと引数を検証する","起点の活性を 1.0 にする","各ステップで活性のある概念から隣接へ decay 倍の活性を加算する","指定ステップ数だけ繰り返し、活性を持つ概念の dict を返す"],"引数":{"net":"意味ネットワーク dict","start":"起点の概念名（concepts に存在すること）","steps":"伝播させるステップ数（0 以上の整数）","decay":"1ステップごとの減衰率（0 より大きく 1 以下）"},"戻り値":"概念名から活性値（float）への dict。起点と到達した概念を含む","エラー":"ネットワーク・起点・steps・decay が不正な時は ValueError"}
def spread_activation(net, start, steps, decay):
    problems = validate_net(net)
    if problems:
        raise ValueError("ネットワークが不正です: " + "; ".join(problems))
    if not isinstance(start, str) or start not in net["concepts"]:
        raise ValueError(f"起点の概念が見つかりません: {start!r}")
    # bool は int の部分型なので、明示的に除外する
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
        raise ValueError("steps は 0 以上の整数である必要があります。")
    if isinstance(decay, bool) or not isinstance(decay, (int, float)) or not (0 < decay <= 1):
        raise ValueError("decay は 0 より大きく 1 以下の数である必要があります。")
    adjacency = _build_adjacency(net)
    # 起点だけを活性 1.0 で開始する
    activation = {start: 1.0}
    for _ in range(steps):
        # 既存の活性は保持したまま、隣接からの寄与を加算する
        following = dict(activation)
        for concept, value in activation.items():
            for neighbor in adjacency.get(concept, ()):
                following[neighbor] = following.get(neighbor, 0.0) + decay * value
        activation = following
    return activation


# {"責務":"活性の高い概念を上位 k 件、名前順で並べて返す","処理":["k が 1 以上の整数か確認する","活性の降順・同値は概念名の昇順で並べる","先頭から min(k, 件数) 件を取り出す"],"引数":{"activation":"概念名から活性値への dict","k":"取り出す件数（1 以上の整数）"},"戻り値":"概念名の list。長さは min(k, 件数)","エラー":"k が 1 以上の整数でない時は ValueError"}
def top_k(activation, k):
    # bool は int の部分型なので、明示的に除外する
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k は 1 以上の整数である必要があります。")
    ranked = sorted(activation.items(), key=lambda item: (-item[1], item[0]))
    return [name for name, _value in ranked[: min(k, len(ranked))]]
