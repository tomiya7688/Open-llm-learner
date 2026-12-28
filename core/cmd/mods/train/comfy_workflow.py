# ComfyUI の API 形式ワークフローを、実行せずに静的に検査する。標準ライブラリだけを使い、ComfyUI サーバーには接続しない。
import heapq


# {"責務":"ComfyUI API形式のワークフローを静的に検査し、問題の一覧と実行順序を返す","処理":["workflow が辞書で、各ノードIDが文字列、各ノード定義が辞書かを確かめる","各ノードの class_type と inputs を検査する","リンク（[ノードID, 出力番号]）の参照先と出力番号を検査する","有効なリンクだけで依存グラフを作り Kahn 法で位相順序を求める","循環があれば order を空にする"],"引数":{"workflow":"ノードID（文字列）からノード定義（class_type と inputs を持つ辞書）への辞書"},"戻り値":"辞書。キー ok は問題が無い時 true、problems は問題説明の文字列の一覧、order はノードIDの位相順の一覧","副作用":"なし。入力の辞書は変更しない","エラー":"workflow が辞書でない、ノードIDが文字列でない、ノード定義が辞書でない時は ValueError（日本語）"}
def check_workflow(workflow):
    # 型の誤りは検査の前提が崩れるため、問題一覧ではなく例外にする
    if not isinstance(workflow, dict):
        raise ValueError("ワークフローは辞書で指定してください")
    for node_id, node in workflow.items():
        if not isinstance(node_id, str):
            raise ValueError("ノードIDは文字列で指定してください")
        if not isinstance(node, dict):
            raise ValueError(f"ノード {node_id} の定義は辞書で指定してください")

    problems = []
    for node_id, node in workflow.items():
        problems.extend(_check_node(node_id, node, workflow))

    # 有効なリンクだけを依存関係に使い、無効なものは problems の報告に任せる
    edges = []
    for consumer, node in workflow.items():
        inputs = node.get("inputs")
        if not isinstance(inputs, dict):
            continue
        for value in inputs.values():
            if _is_valid_link(value, workflow):
                edges.append((value[0], consumer))

    order = _topological_order(workflow, edges)
    if order is None:
        # 循環に含まれるノードと、その後段にあるノードを列挙する
        order = []
        problems.append("循環があります（対象のノード: " + ", ".join(sorted(workflow)) + "）")
    return {"ok": not problems, "problems": problems, "order": order}


# {"責務":"1つのノード定義の class_type、inputs、リンクの参照先を検査し、問題の文字列の一覧を返す","処理":["class_type が空でない文字列かを確かめる","inputs が辞書かを確かめる","inputs の各値がリンクなら参照先と出力番号を確かめる"],"引数":{"node_id":"検査するノードのID","node":"ノード定義の辞書","workflow":"全体のワークフロー（参照先の存在確認に使う）"},"戻り値":"問題説明の文字列の一覧。問題が無い時は空の一覧","副作用":"なし","エラー":"なし。問題は戻り値の一覧に入れる"}
def _check_node(node_id, node, workflow):
    problems = []
    class_type = node.get("class_type")
    if not isinstance(class_type, str) or not class_type.strip():
        problems.append(f"ノード {node_id}: class_type が空でない文字列ではありません")

    inputs = node.get("inputs")
    if not isinstance(inputs, dict):
        problems.append(f"ノード {node_id}: inputs が辞書ではありません")
        return problems

    for name, value in inputs.items():
        # リンクの形をしている値だけを参照先として検査する
        if not _is_link(value):
            continue
        target, output_index = value
        if not isinstance(target, str) or target not in workflow:
            problems.append(f"ノード {node_id} の入力 {name}: 存在しないノードを参照しています（{target!r}）")
        if not _is_index(output_index):
            problems.append(f"ノード {node_id} の入力 {name}: 出力番号が0以上の整数ではありません（{output_index!r}）")
    return problems


# {"責務":"入力値が、ノードID と出力番号の組（長さ2の一覧）の形をしているかを判定する","処理":["値が一覧で、要素が2つかを確かめる"],"引数":{"value":"入力値"},"戻り値":"リンクの形なら true、そうでなければ false","副作用":"なし","エラー":"なし"}
def _is_link(value):
    return isinstance(value, list) and len(value) == 2


# {"責務":"出力番号が0以上の整数（真偽値は除く）かを判定する","処理":["int 型で、真偽値でなく、0以上かを確かめる"],"引数":{"value":"出力番号"},"戻り値":"条件を満たす時 true、そうでなければ false","副作用":"なし","エラー":"なし"}
def _is_index(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


# {"責務":"入力値が、存在するノードを指す正しいリンクかを判定する","処理":["リンクの形かを確かめる","参照先が文字列で、ワークフローに存在するかを確かめる","出力番号が0以上の整数かを確かめる"],"引数":{"value":"入力値","workflow":"全体のワークフロー"},"戻り値":"有効なリンクなら true、そうでなければ false","副作用":"なし","エラー":"なし"}
def _is_valid_link(value, workflow):
    if not _is_link(value):
        return False
    target, output_index = value
    return isinstance(target, str) and target in workflow and _is_index(output_index)


# {"責務":"依存関係の辺から、Kahn 法で位相順序を求める。同じ順位のノードはIDの昇順で並べる","処理":["各ノードの入次数と後続ノードの一覧を作る","入次数が0のノードを最小ヒープに入れる","最小のIDを取り出し、後続の入次数を減らす","取り出したノード数が全体と一致しなければ循環とみなす"],"引数":{"workflow":"全体のワークフロー","edges":"（生成元ノードID, 参照先ノードID）の組の一覧。参照先が生成元に依存する"},"戻り値":"位相順のノードIDの一覧。循環がある時は None","副作用":"なし","エラー":"なし"}
def _topological_order(workflow, edges):
    indegree = {node_id: 0 for node_id in workflow}
    users = {node_id: [] for node_id in workflow}
    for producer, consumer in edges:
        users[producer].append(consumer)
        indegree[consumer] += 1

    # 最小ヒープで、入次数が0のIDを昇順に取り出す
    ready = [node_id for node_id, count in indegree.items() if count == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        node_id = heapq.heappop(ready)
        order.append(node_id)
        for consumer in users[node_id]:
            indegree[consumer] -= 1
            if indegree[consumer] == 0:
                heapq.heappush(ready, consumer)

    # 全ノードを取り出せなければ、循環が残っている
    if len(order) != len(workflow):
        return None
    return order
