"""Issue #150: 変化駆動の局所伝播。

変化したノードの下流だけを再計算する。標準ライブラリのみを使う純関数の集まりで、
ネットワークは {"deps": {ノード: [上流ノードのリスト]}} の辞書で表す。
"""

import heapq


# {"責務":"ネットワーク辞書から依存先の辞書を取り出して検査する","処理":["net が辞書か確認する","deps キーの有無と型を確認する"],"引数":{"net":"deps を持つネットワーク辞書"},"戻り値":"ノード名から上流ノードのリストへの辞書","エラー":"net が辞書でなければ TypeError、deps が無ければ ValueError"}
def _deps_of(net):
    # 辞書型と deps キーの存在を検査し、依存先の辞書を返す
    if not isinstance(net, dict):
        raise TypeError("net は辞書で指定してください")
    if "deps" not in net:
        raise ValueError("net に deps キーがありません")
    deps = net["deps"]
    if not isinstance(deps, dict):
        raise TypeError("deps は辞書で指定してください")
    return deps


# {"責務":"ネットワークの位相順（上流が先）を求める","処理":["未知の上流ノードがないか検査する","Kahn法で入次数0のノードから順に取り出す","取り出せなかったノードがあれば循環としてエラーにする"],"引数":{"net":"deps を持つネットワーク辞書（非循環）"},"戻り値":"全ノードを上流が先に並べたノード名のリスト","エラー":"未知の上流ノードがある場合、または循環がある場合に ValueError"}
def topo_order(net):
    deps = _deps_of(net)
    # 未知の上流ノードを先に検出する
    for node, ups in deps.items():
        for up in ups:
            if up not in deps:
                raise ValueError(f"未知の上流ノードです: {node} <- {up}")
    # 重複した上流は1回として数える
    indeg = {node: len(set(ups)) for node, ups in deps.items()}
    children = {node: [] for node in deps}
    for node, ups in deps.items():
        for up in set(ups):
            children[up].append(node)
    # 同じ入力に対して同じ順序になるよう、ノード名の小さい順に取り出す
    heap = [node for node in deps if indeg[node] == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        node = heapq.heappop(heap)
        order.append(node)
        for child in children[node]:
            indeg[child] -= 1
            if indeg[child] == 0:
                heapq.heappush(heap, child)
    if len(order) != len(deps):
        raise ValueError("循環（サイクル）を含むため位相順を求められません")
    return order


# {"責務":"変化したノードから再計算が必要な下流ノードを位相順で求める","処理":["changed が未知のノードでないか検査する","位相順に走査し、上流に変化済みノードがあるものだけを対象にする","変化したノード自身は対象に含めない"],"引数":{"net":"deps を持つネットワーク辞書","changed":"値が変化したノード名のリスト"},"戻り値":"再計算対象のノード名のリスト（位相順）","エラー":"changed が未知のノードを含む場合に ValueError"}
def _affected_order(net, changed):
    deps = _deps_of(net)
    if not isinstance(changed, (list, tuple, set)):
        raise TypeError("changed はリストで指定してください")
    for node in changed:
        if node not in deps:
            raise ValueError(f"未知の変化ノードです: {node}")
    dirty = set(changed)
    result = []
    for node in topo_order(net):
        if node in dirty:
            # 変化したノード自身は再計算しない
            continue
        if any(up in dirty for up in deps[node]):
            dirty.add(node)
            result.append(node)
    return result


# {"責務":"変化したノードの下流だけを再計算し、新しい値の辞書を返す","処理":["再計算対象を位相順に求める","各対象の上流の値を集めて fn を呼ぶ","元の values は変更せず、コピーに結果を入れて返す"],"引数":{"net":"deps を持つネットワーク辞書","values":"ノード名から数値への辞書（変化後の値を含む）","changed":"値が変化したノード名のリスト","fn":"fn(ノード名, 上流の値の辞書) -> 数値 の関数"},"戻り値":"再計算後の値の新しい辞書","エラー":"未知のノード、上流の値の欠落、型の誤りなどで ValueError または TypeError"}
def propagate(net, values, changed, fn):
    deps = _deps_of(net)
    if not isinstance(values, dict):
        raise TypeError("values は辞書で指定してください")
    if not callable(fn):
        raise TypeError("fn は呼び出し可能な関数で指定してください")
    order = _affected_order(net, changed)
    # 元の辞書を書き換えないようコピーして使う
    new_values = dict(values)
    for node in order:
        up_values = {}
        for up in dict.fromkeys(deps[node]):
            if up not in new_values:
                raise ValueError(f"上流ノードの値がありません: {up}")
            up_values[up] = new_values[up]
        new_values[node] = fn(node, up_values)
    return new_values


# {"責務":"変化により再計算されるノード数を数える","処理":["再計算対象のノードを求める","対象の個数を返す（fn は呼ばない）"],"引数":{"net":"deps を持つネットワーク辞書","changed":"値が変化したノード名のリスト"},"戻り値":"再計算対象のノード数","エラー":"changed が未知のノードを含む場合に ValueError"}
def recomputed_count(net, changed):
    return len(_affected_order(net, changed))
