# エージェントプリセットの検証・展開と、構成グラフの実行順序（トポロジカル順）を求める純粋関数群
# 標準ライブラリのみを使う。ファイルの読み書き・学習・実行は行わず、渡された dict と list だけを扱う
import heapq


# {"責務":"プリセット dict の形式と内容を検査し、問題の一覧を日本語で返す","処理":["preset が dict かを確認する","name・agents・files の型と必須性を確認する","agents の id と role が str か、id が重複しないかを確認する","files の path と from が str か、path が相対パスか（先頭の / や .. が無いか）を確認する","files の path が重複しないかを確認する"],"引数":{"preset":"{\"name\": str, \"agents\": [{\"id\": str, \"role\": str}], \"files\": [{\"path\": str, \"from\": str}]}"},"戻り値":"問題の日本語メッセージのリスト。問題が無ければ空のリスト","エラー":"例外は送出しない。問題は戻り値のリストで返す"}
def validate_preset(preset):
    # 問題を集めるリスト。途中で止めず全件を返す
    problems = []
    # 最上位は dict でなければ以降の検査ができない
    if not isinstance(preset, dict):
        return ["プリセットは dict である必要があります"]
    # name は表示用の文字列
    if not isinstance(preset.get("name"), str):
        problems.append("name は文字列である必要があります")
    # agents と files はリストでなければならない
    agents = preset.get("agents")
    files = preset.get("files")
    if not isinstance(agents, list):
        problems.append("agents はリストである必要があります")
        agents = []
    if not isinstance(files, list):
        problems.append("files はリストである必要があります")
        files = []
    # エージェントの id 重複を検出するための集合
    seen_ids = set()
    for index, agent in enumerate(agents):
        # 各要素は dict で id と role を持つ必要がある
        if not isinstance(agent, dict):
            problems.append("agents[%d] は dict である必要があります" % index)
            continue
        agent_id = agent.get("id")
        if not isinstance(agent.get("role"), str):
            problems.append("agents[%d] の role は文字列である必要があります" % index)
        if not isinstance(agent_id, str):
            problems.append("agents[%d] の id は文字列である必要があります" % index)
            continue
        # 同じ id が二度目に現れたら重複として記録する
        if agent_id in seen_ids:
            problems.append("エージェント id が重複しています: " + agent_id)
        seen_ids.add(agent_id)
    # ファイルのパス重複を検出するための集合
    seen_paths = set()
    for index, item in enumerate(files):
        # 各要素は dict で path と from を持つ必要がある
        if not isinstance(item, dict):
            problems.append("files[%d] は dict である必要があります" % index)
            continue
        path = item.get("path")
        if not isinstance(item.get("from"), str):
            problems.append("files[%d] の from は文字列である必要があります" % index)
        if not isinstance(path, str):
            problems.append("files[%d] の path は文字列である必要があります" % index)
            continue
        # 絶対パスや親ディレクトリへの移動は展開先の外を指すので許さない
        if _is_unsafe_path(path):
            problems.append("path は相対パスで、.. を含めないでください: " + path)
            continue
        # 同じ path が二度現れると展開先が衝突する
        if path in seen_paths:
            problems.append("ファイル path が重複しています: " + path)
        seen_paths.add(path)
    return problems


# {"責務":"パスが展開先の外を指す危険な形（先頭の / や \\、.. の区切り）かを判定する","処理":["先頭が / または \\ なら危険とする","区切り文字 / と \\ で分けた要素に .. があれば危険とする"],"引数":{"path":"検査するパス文字列"},"戻り値":"危険な形なら True、そうでなければ False","エラー":"例外は送出しない"}
def _is_unsafe_path(path):
    # 先頭の区切りは絶対パスの印
    if path.startswith("/") or path.startswith("\\"):
        return True
    # 区切りで分けた要素に .. があれば親への移動になる
    parts = path.replace("\\", "/").split("/")
    return ".." in parts


# {"責務":"プリセットを検証し、問題が無ければ展開先のファイル一覧とエージェント順を返す","処理":["validate_preset で検査する","問題があれば問題一覧を含む ValueError を送出する","ファイルの path を並べ替えて project_files にする","エージェントの id を定義順のまま agents にする"],"引数":{"preset":"validate_preset と同じ形式の dict"},"戻り値":"{\"project_files\": 並べ替えた path のリスト, \"agents\": エージェント id のリスト（定義順）}","エラー":"問題がある場合は ValueError（日本語の問題一覧を含む）"}
def expand_preset(preset):
    # 先に全件検査し、一件でも問題があれば展開しない
    problems = validate_preset(preset)
    if problems:
        raise ValueError("プリセットに問題があります: " + "; ".join(problems))
    # 検証済みなので安全に取り出せる
    project_files = sorted(item["path"] for item in preset["files"])
    agents = [agent["id"] for agent in preset["agents"]]
    return {"project_files": project_files, "agents": agents}


# {"責務":"ノード名のリストと (a, b) の依存辺から、a を b より前に置く順序を Kahn 法で求める","処理":["nodes が str のリストで重複が無いかを確認する","edges が二要素の list か tuple で、両端が nodes にあるかを確認する","入次数 0 のノードを名前順の優先度付きキューで取り出す","取り出したノードの出る辺を消し、新たに入次数 0 になったものを積む","全ノードを出せなければ循環として ValueError を送出する"],"引数":{"nodes":"ノード名（str）のリスト","edges":"(a, b) の二要素 list または tuple のリスト。a が b より前"},"戻り値":"ノード名のリストで、依存を満たす実行順","エラー":"型の誤り・未知のノード・重複ノードは ValueError。循環は ValueError（日本語）"}
def topo_order(nodes, edges):
    # ノードは str のリストに限る
    if not isinstance(nodes, list) or not all(isinstance(n, str) for n in nodes):
        raise ValueError("nodes は文字列のリストである必要があります")
    # 同じ名前が二度あると順序が定まらない
    if len(set(nodes)) != len(nodes):
        raise ValueError("nodes に重複したノード名があります")
    if not isinstance(edges, list):
        raise ValueError("edges はリストである必要があります")
    node_set = set(nodes)
    # 同じ依存の重複は一度だけ数える
    pairs = set()
    for edge in edges:
        if not isinstance(edge, (list, tuple)) or len(edge) != 2:
            raise ValueError("edges の各要素は二要素の (a, b) である必要があります")
        a, b = edge
        if not isinstance(a, str) or not isinstance(b, str):
            raise ValueError("edges の要素は文字列である必要があります")
        if a not in node_set or b not in node_set:
            raise ValueError("edges に未知のノードがあります: " + str((a, b)))
        pairs.add((a, b))
    # 後続の一覧と入次数を作る
    successors = {n: [] for n in nodes}
    indegree = {n: 0 for n in nodes}
    for a, b in pairs:
        successors[a].append(b)
        indegree[b] += 1
    # 入次数 0 のノードを名前順に取り出す
    ready = [n for n in nodes if indegree[n] == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        current = heapq.heappop(ready)
        order.append(current)
        for nxt in successors[current]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(ready, nxt)
    # 全ノードが出なければ循環が残っている
    if len(order) != len(nodes):
        raise ValueError("構成グラフに循環があるため順序を決められません")
    return order
