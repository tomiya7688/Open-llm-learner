"""process tree の停止順を決める純粋な計画モジュールです。信号は送らず、OS のプロセス表も読みません。"""


# {"責務":"木の全ての節が形式どおりで、親子の参照が互いに一致するかを検査する","処理":["pid が文字列か確かめる","各節が parent と children を持つ辞書か確かめる","親と子が木の中にあるかを確かめる","子の parent が自分の pid を指すかを確かめる"],"引数":{"tree":"pid（文字列）から節への辞書"},"戻り値":"なし（不正があれば例外）","副作用":"なし","エラー":"形式や参照の不正は ValueError（日本語）"}
def _check_tree(tree):
    # 形式を先に全件検査し、そのあとで参照を検査する（参照先の節の形式が壊れていても安全に比べるため）。
    for pid, node in tree.items():
        if not isinstance(pid, str):
            raise ValueError("pid は文字列で指定してください")
        if not isinstance(node, dict) or "parent" not in node or "children" not in node:
            raise ValueError(f"節の形式が不正です: {pid}")
        if not isinstance(node["children"], list):
            raise ValueError(f"children は列で指定してください: {pid}")
    for pid, node in tree.items():
        parent = node["parent"]
        if parent is not None and (not isinstance(parent, str) or parent not in tree):
            raise ValueError(f"親が木にありません: {pid}")
        for child in node["children"]:
            if not isinstance(child, str) or child not in tree:
                raise ValueError(f"子が木にありません: {child}")
            # 子の parent が今の節を指していなければ、木の親子関係が食い違っている。
            if tree[child]["parent"] != pid:
                raise ValueError(f"親子の参照が一致しません: {child}")


# {"責務":"根から子をたどり、子を先・根を最後にした停止順を計算する","処理":["tree と root の型を確かめる","root が木にあるかを確かめる","木全体の形式と参照を検査する","反復の後順たどりで停止順を作る","循環や複数の親からの参照を ValueError にする"],"引数":{"tree":"pid（文字列）から {parent, children} への辞書","root":"根の pid（文字列）"},"戻り値":"停止すべき pid の列。深い子から順に並び、根が最後になる","副作用":"なし（信号は送らない）","エラー":"型の誤り・根の不在・循環・未知の子・親子の不一致は ValueError（日本語）"}
def plan_stop(tree, root):
    if not isinstance(tree, dict):
        raise ValueError("tree は辞書で指定してください")
    if not isinstance(root, str):
        raise ValueError("root は文字列の pid で指定してください")
    if root not in tree:
        raise ValueError(f"根のプロセスが木にありません: {root}")
    _check_tree(tree)

    order = []
    # 状態: "active" は今たどっている途中の節、"done" は後順に並べ終えた節。
    state = {root: "active"}
    # 再帰を使うと深い木で上限を超えるため、(pid, 次に見る子の添字) を積んで反復でたどる。
    stack = [(root, 0)]
    while stack:
        pid, index = stack[-1]
        children = tree[pid]["children"]
        if index < len(children):
            stack[-1] = (pid, index + 1)
            child = children[index]
            if child not in state:
                state[child] = "active"
                stack.append((child, 0))
            elif state[child] == "active":
                raise ValueError(f"循環があります: {child}")
            else:
                raise ValueError(f"子が複数の親から参照されています: {child}")
        else:
            # 子を全て並べ終えたので、この節を後順の列に入れる。
            stack.pop()
            state[pid] = "done"
            order.append(pid)
    return order


# {"責務":"停止順から、人が読む手順の説明（件数と各手順の文）を作る","処理":["order が列で、要素が重複しない文字列か確かめる","先頭から順に子の手順の文を作る","最後の要素だけ根の手順の文にする"],"引数":{"order":"plan_stop が返した pid の列"},"戻り値":"{\"count\": 件数, \"steps\": [手順の文]}","副作用":"なし","エラー":"列でない・要素が文字列でない・重複がある時は ValueError（日本語）"}
def stop_summary(order):
    if not isinstance(order, list):
        raise ValueError("停止順は列で指定してください")
    seen = set()
    for pid in order:
        if not isinstance(pid, str):
            raise ValueError("停止順の要素は文字列の pid にしてください")
        if pid in seen:
            raise ValueError(f"停止順に同じ pid が重複しています: {pid}")
        seen.add(pid)

    steps = []
    last = len(order) - 1
    for index, pid in enumerate(order):
        # 根は必ず最後に来るので、最後の要素だけ根の文にする。
        if index == last:
            steps.append(f"根のプロセス {pid} を止める")
        else:
            steps.append(f"子プロセス {pid} を止める")
    return {"count": len(order), "steps": steps}
