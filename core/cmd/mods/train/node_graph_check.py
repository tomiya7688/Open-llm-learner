# ノードの組み合わせ DSL（直列の鎖）を検査する（G1）。DSL を辞書で受け取り、問題の文字列の列を返す。
# 外部への通信・ファイルの読み書き・学習の起動は行わない（純粋な関数にして試験を固定する）。
# {"責務":{"module":"直列の DSL の形と規則を検査し、問題の列を返す"},
#  "処理":["_check_nodes: 節の id の一意性・種類・次元の形を検査する","_check_edges: 接続の端点の存在を検査する","_check_chain: 入口・出口・分岐・循環を検査する","_check_dims: 隣り合う節の次元の一致を検査する","check_graph: 上の検査を順に行い、問題を集める"],
#  "補足":"検査は規則 1〜6（設計書 node-graph-composition.md の 3 節）のうち、G1 で扱う 1〜5 と出口の一つ性を行う。出口が head かどうか（規則 6）は G2 で扱う。"}
# DSL の形: {"nodes": [{"id": str, "type": str, "params": {...}}], "edges": [[from_id, to_id], ...]}

# 部品の種類の既知の集合。ここにない種類は「未実装」として拒否する。
KNOWN_TYPES = frozenset({"embed", "block", "head"})


# {"責務":{"_is_positive_int":"値が正の整数かを判定する（bool は整数として扱わない）"},
#  "処理":["bool を除外する","int であり 0 より大きいかを返す"],
#  "引数":{"value":"判定する値"},
#  "戻り値":{"判定":"正の整数なら True"},
#  "副作用":"なし"}
def _is_positive_int(value):
    # bool は int の仲間だが、次元の値としては使わない
    if isinstance(value, bool):
        return False
    return isinstance(value, int) and value > 0


# {"責務":{"_node_dims":"節の入力と出力の次元を、params の dim から求める"},
#  "処理":["params が辞書なら dim を取り出す","embed は入力の次元を持たない（入力は語の番号）","head は入力の次元を dim で持つ（省略可）","block は入力と出力を dim で持つ"],
#  "引数":{"node":"検査済みの節の辞書"},
#  "戻り値":{"次元":"(入力の次元, 出力の次元) の組。不明な所は None"},
#  "副作用":"なし"}
def _node_dims(node):
    params = node.get("params")
    dim = params.get("dim") if isinstance(params, dict) else None
    # 次元が正の整数でない時は、_check_nodes で問題にしてあるので None とする
    if not _is_positive_int(dim):
        dim = None
    node_type = node.get("type")
    if node_type == "embed":
        return (None, dim)
    if node_type == "head":
        return (dim, None)
    return (dim, dim)


# {"責務":{"_check_nodes":"節の一覧を検査し、id の一意性・種類・dim の形の問題を返す"},
#  "処理":["節が辞書で id と type が文字列かを確かめる","id の重複を見つける","type が既知の集合にあるかを確かめる","params が辞書で、dim があれば正の整数かを確かめる"],
#  "引数":{"nodes":"DSL の nodes の値"},
#  "戻り値":{"問題":"問題の文字列の列。問題が無ければ空の列"},
#  "副作用":"なし"}
def _check_nodes(nodes):
    problems = []
    if not isinstance(nodes, list):
        return ["nodes は配列である必要があります"]
    if not nodes:
        return ["節（nodes）が一つもありません"]

    seen_ids = set()
    for index, node in enumerate(nodes):
        # 節の形が辞書でない時は、以降の検査ができないので次の節へ進む
        if not isinstance(node, dict):
            problems.append(f"節 {index} は辞書である必要があります")
            continue
        node_id = node.get("id")
        node_type = node.get("type")
        if not isinstance(node_id, str) or not node_id:
            problems.append(f"節 {index} の id は空でない文字列である必要があります")
            continue
        # 同じ id が二度目以降に出たら重複として問題にする（最初の一つだけを正とする）
        if node_id in seen_ids:
            problems.append(f"節の id が重複しています: {node_id}")
        seen_ids.add(node_id)
        if node_type not in KNOWN_TYPES:
            problems.append(f"節 {node_id} の種類が未知、または未実装です: {node_type}")
        params = node.get("params")
        if params is not None and not isinstance(params, dict):
            problems.append(f"節 {node_id} の params は辞書である必要があります")
        elif isinstance(params, dict) and "dim" in params and not _is_positive_int(params["dim"]):
            problems.append(f"節 {node_id} の dim は正の整数である必要があります")
    return problems


# {"責務":{"_first_nodes_by_id":"節の一覧から、id をキーとする辞書を作る（重複は最初の一つを残す）"},
#  "処理":["辞書でない節と id が文字列でない節を飛ばす","同じ id は最初に出た節を残す"],
#  "引数":{"nodes":"DSL の nodes の値（配列）"},
#  "戻り値":{"節":"id から節の辞書への対応"},
#  "副作用":"なし"}
def _first_nodes_by_id(nodes):
    by_id = {}
    for node in nodes:
        if not isinstance(node, dict):
            continue
        node_id = node.get("id")
        if isinstance(node_id, str) and node_id and node_id not in by_id:
            by_id[node_id] = node
    return by_id


# {"責務":{"_check_edges":"接続の形と端点の存在を検査し、有効な接続の列を返す"},
#  "処理":["edges が配列かを確かめる","各接続が二つの id の組かを確かめる","端点が節の id として存在するかを確かめる","有効な接続だけを集める"],
#  "引数":{"edges":"DSL の edges の値","by_id":"id から節への対応"},
#  "戻り値":{"問題":"問題の文字列の列","有効な接続":"両端が存在する接続 (from_id, to_id) の列"},
#  "副作用":"なし"}
def _check_edges(edges, by_id):
    problems = []
    valid = []
    if not isinstance(edges, list):
        return (["edges は配列である必要があります"], valid)
    for index, edge in enumerate(edges):
        if not isinstance(edge, list) or len(edge) != 2:
            problems.append(f"接続 {index} は [from, to] の二つの id である必要があります")
            continue
        source, target = edge
        # 文字列でない端点は id として存在しないので、辞書の検索（ハッシュ）に渡さずに問題にする
        missing = [name for name in (source, target)
                   if not isinstance(name, str) or name not in by_id]
        for name in missing:
            problems.append(f"接続 {index} の端点が存在しません: {name}")
        if not missing:
            valid.append((source, target))
    return (problems, valid)


# {"責務":{"_check_chain":"有効な接続から、直列の一本の鎖になっているかを検査する"},
#  "処理":["各節の入次数と出次数を数える","入口（入次数 0）が一つかを確かめる","出口（出次数 0）が一つあるかを確かめる","分岐（出次数・入次数が 2 以上）を拒否する","入口から鎖をたどり、全ての節を通るかを確かめる（循環や離れた節を拒否する）"],
#  "引数":{"node_ids":"節の id の列（重複なし・順序は節の並び）","valid_edges":"有効な接続 (from_id, to_id) の列"},
#  "戻り値":{"問題":"問題の文字列の列。問題が無ければ空の列"},
#  "副作用":"なし"}
def _check_chain(node_ids, valid_edges):
    problems = []
    if not node_ids:
        return problems

    indegree = {node_id: 0 for node_id in node_ids}
    outdegree = {node_id: 0 for node_id in node_ids}
    next_of = {}
    for source, target in valid_edges:
        outdegree[source] += 1
        indegree[target] += 1
        next_of[source] = target

    # 入口と出口の数を確かめる。出口が無いのは循環の時にも起きる
    entries = [node_id for node_id in node_ids if indegree[node_id] == 0]
    exits = [node_id for node_id in node_ids if outdegree[node_id] == 0]
    if len(entries) != 1:
        problems.append(f"入口は一つである必要があります（現在 {len(entries)} 個）")
    if len(exits) == 0:
        problems.append("出口がありません（循環している可能性があります）")
    elif len(exits) > 1:
        problems.append(f"出口は一つである必要があります（現在 {len(exits)} 個）")

    # 直列の鎖では、どの節も入次数と出次数が 1 以下
    for node_id in node_ids:
        if indegree[node_id] > 1 or outdegree[node_id] > 1:
            problems.append(f"分岐または合流は未対応です（G4 で扱います）: {node_id}")

    # 入口から鎖をたどり、全ての節を一度ずつ通るかを確かめる
    if len(entries) == 1:
        visited = set()
        current = entries[0]
        while current is not None and current not in visited:
            visited.add(current)
            current = next_of.get(current)
        if len(visited) != len(node_ids):
            problems.append("循環、または入口からつながらない節があります")
    return problems


# {"責務":{"_check_dims":"鎖の隣り合う節の次元（dim）が一致するかを検査する"},
#  "処理":["各有効な接続について、元の出力の次元と先の入力の次元を求める","両方が分かっていて違えば問題にする"],
#  "引数":{"valid_edges":"有効な接続 (from_id, to_id) の列","by_id":"id から節への対応"},
#  "戻り値":{"問題":"問題の文字列の列。問題が無ければ空の列"},
#  "副作用":"なし"}
def _check_dims(valid_edges, by_id):
    problems = []
    for source, target in valid_edges:
        _, out_dim = _node_dims(by_id[source])
        in_dim, _ = _node_dims(by_id[target])
        # どちらかの次元が不明（省略や不正）な時は、ここでは判定しない
        if out_dim is not None and in_dim is not None and out_dim != in_dim:
            problems.append(f"次元が合いません: {source}（出力 {out_dim}）→ {target}（入力 {in_dim}）")
    return problems


# {"責務":{"check_graph":"直列の DSL を検査し、問題の文字列の列を返す"},
#  "処理":["DSL が辞書で nodes と edges を持つかを確かめる","節の検査（id・種類・dim）を行う","接続の端点を検査し、有効な接続を集める","鎖の形（入口・出口・分岐・循環）を検査する","隣り合う節の次元の一致を検査する","問題を順に集めて返す"],
#  "引数":{"dsl":"DSL の辞書（format・version・nodes・edges を持つ）"},
#  "戻り値":{"問題":"問題の文字列の列。問題が無ければ空の列"},
#  "副作用":"なし",
#  "エラー":"例外は投げず、形の違いも問題の列として返す"}
def check_graph(dsl):
    if not isinstance(dsl, dict):
        return ["DSL は辞書である必要があります"]
    if "nodes" not in dsl:
        return ["nodes がありません"]
    if "edges" not in dsl:
        return ["edges がありません"]

    nodes = dsl["nodes"]
    problems = _check_nodes(nodes)
    # 節の一覧が配列でない時は、接続と鎖の検査を行えないので、ここで返す
    if not isinstance(nodes, list) or not nodes:
        return problems

    by_id = _first_nodes_by_id(nodes)
    edge_problems, valid_edges = _check_edges(dsl["edges"], by_id)
    problems.extend(edge_problems)

    # 節の id の順序（節の並び）を保ったまま、一意な id の列を作る
    node_ids = list(dict.fromkeys(
        node["id"] for node in nodes
        if isinstance(node, dict) and isinstance(node.get("id"), str) and node.get("id")
    ))
    problems.extend(_check_chain(node_ids, valid_edges))
    problems.extend(_check_dims(valid_edges, by_id))
    return problems
