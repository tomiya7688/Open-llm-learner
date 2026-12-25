"""意味グラフと関係の中間表現（CIR）を扱う純粋関数群（Issue #148）。

標準ライブラリのみを使い、外部通信や実データの読み込みは行いません。
グラフは {"nodes": list[str], "edges": list[[始点, ラベル, 終点]]} の辞書で表します。
入力のグラフは書き換えません。
"""

import copy


# {"責務":"グラフ辞書の整合性を検査し、問題の一覧を日本語で返す","処理":["辞書とnodes・edgesの型を確認する","ノードの重複と非文字列を検出する","辺の形式・ラベル・端点を確認する"],"引数":{"g":"検査対象のグラフ辞書"},"戻り値":"問題の日本語メッセージのリスト（空なら問題なし）","エラー":"例外は送出せず、問題を戻り値に入れる"}
def validate_graph(g):
    # 辞書でない場合は以降の検査ができないので、ここで打ち切ります。
    if not isinstance(g, dict):
        return ["グラフは辞書である必要があります。"]
    problems = []
    nodes = g.get("nodes")
    edges = g.get("edges")
    if not isinstance(nodes, list):
        problems.append("nodes はリストである必要があります。")
        nodes = []
    if not isinstance(edges, list):
        problems.append("edges はリストである必要があります。")
        edges = []

    # ノードの重複を報告します。同じ名前の重複は1回だけ報告します。
    seen = set()
    reported = set()
    for n in nodes:
        if not isinstance(n, str):
            problems.append(f"ノードは文字列である必要があります: {n!r}")
            continue
        if n in seen and n not in reported:
            problems.append(f"ノードが重複しています: {n}")
            reported.add(n)
        seen.add(n)

    # 辺の形式、ラベル、端点を順に確かめます。
    for i, e in enumerate(edges):
        if not isinstance(e, list) or len(e) != 3:
            problems.append(f"辺{i}は [始点, ラベル, 終点] の3要素である必要があります。")
            continue
        src, label, dst = e
        if not isinstance(label, str) or label == "":
            problems.append(f"辺{i}のラベルは空でない文字列である必要があります。")
        for end in (src, dst):
            if not isinstance(end, str) or end not in seen:
                problems.append(f"辺{i}の端点がノードにありません: {end!r}")
    return problems


# {"責務":"グラフに辺を1本追加した新しいグラフを返す","処理":["始点・ラベル・終点が空でない文字列か確かめる","元のグラフを複製する","足りないノードを末尾に追加する","辺を末尾に追加する"],"引数":{"g":"元のグラフ辞書","src":"始点ノード名","label":"関係のラベル","dst":"終点ノード名"},"戻り値":"辺を追加した新しいグラフ辞書（元の辞書は変わらない）","エラー":"空文字列や文字列以外の値が渡された時にValueErrorを送出する"}
def add_edge(g, src, label, dst):
    for name, value in (("始点", src), ("ラベル", label), ("終点", dst)):
        if not isinstance(value, str) or value == "":
            raise ValueError(f"{name}は空でない文字列である必要があります。")
    # 深い複製を作り、元の辞書や内部のリストを共有しないようにします。
    new_g = copy.deepcopy(g)
    nodes = new_g.setdefault("nodes", [])
    edges = new_g.setdefault("edges", [])
    for n in (src, dst):
        if n not in nodes:
            nodes.append(n)
    edges.append([src, label, dst])
    return new_g


# {"責務":"指定ノードから出る辺の終点を、辺の順に重複なしで返す","処理":["グラフの妥当性を確かめる","始点が一致する辺を順に見る","ラベル指定がある場合は一致するものだけ残す","重複しない終点を追加する"],"引数":{"g":"グラフ辞書","node":"始点ノード名","label":"絞り込むラベル（Noneなら全ラベル）"},"戻り値":"終点ノード名のリスト","エラー":"グラフが不正な時にValueErrorを送出する"}
def neighbors(g, node, label=None):
    problems = validate_graph(g)
    if problems:
        raise ValueError("グラフが不正なため隣接を求められません: " + "; ".join(problems))
    result = []
    for src, lbl, dst in g["edges"]:
        if src != node:
            continue
        if label is not None and lbl != label:
            continue
        if dst not in result:
            result.append(dst)
    return result


# {"責務":"グラフを、1辺1行の中間表現（CIR）の行リストに変換する","処理":["グラフの妥当性を確かめる","名前に空文字や空白が無いか確かめる","各辺を「始点 ラベル 終点」の行にする","行を辞書順に並べる"],"引数":{"g":"グラフ辞書"},"戻り値":"CIRの行のリスト（辞書順）","エラー":"グラフが不正な時、または名前に空文字や空白が含まれる時にValueErrorを送出する"}
def to_cir(g):
    problems = validate_graph(g)
    if problems:
        raise ValueError("グラフが不正なためCIRに変換できません: " + "; ".join(problems))
    # 空白で区切るため、名前に空文字や空白があるとCIRに表せません。
    for n in g["nodes"]:
        if n == "" or " " in n:
            raise ValueError(f"CIRでは空文字や空白を含む名前を表せません: {n!r}")
    for src, label, dst in g["edges"]:
        if label == "" or " " in label:
            raise ValueError(f"CIRでは空白を含むラベルを表せません: {label!r}")
    lines = [f"{src} {label} {dst}" for src, label, dst in g["edges"]]
    return sorted(lines)


# {"責務":"CIRの行リストを、グラフ辞書に戻す","処理":["各行を1個の空白で分割する","要素が3個でなく空要素を含む行をエラーにする","始点と終点をノードの集合に加える","ノードを辞書順に並べて辞書を作る"],"引数":{"lines":"「始点 ラベル 終点」の形式の行のリスト"},"戻り値":"nodes（辞書順・重複なし）とedgesを持つグラフ辞書","エラー":"形式に合わない行があった時にValueErrorを送出する"}
def from_cir(lines):
    edges = []
    nodes = set()
    for i, line in enumerate(lines):
        fields = line.split(" ")
        if len(fields) != 3 or "" in fields:
            raise ValueError(
                f"{i + 1}行目はCIRの形式（始点 ラベル 終点）ではありません: {line!r}"
            )
        src, label, dst = fields
        edges.append([src, label, dst])
        nodes.add(src)
        nodes.add(dst)
    return {"nodes": sorted(nodes), "edges": edges}
