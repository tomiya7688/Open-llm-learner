# 直列の DSL（ノードの組み合わせ）を、学習の構造の設定（trainer の cfg 辞書）へ写す（G2）。
# 先に node_graph_check.check_graph で検査し、問題があれば ValueError にする。純粋な関数で、学習の起動や通信は行わない。
# {"責務":{"module":"検査を通った直列の DSL を、trainer の cfg 辞書（arch・d_model・n_layer・n_head）へ写す"},
#  "処理":["check_graph で検査し、問題があれば ValueError にする","入口から鎖の順に節をたどる","入口は embed、出口は head であることを確かめる","中間の節は block であり、arch が一つに揃うことを確かめる","embed と block の dim から d_model を、block の数から n_layer を求める"],
#  "補足":"trainer.py は読むだけで変更しない。語彙の大きさは学習の tokenizer で決まるので、head の vocab は cfg に写さない。"}
from node_graph_check import check_graph

# 学習の構造の名前（trainer.py の ARCHES と同じ並び。trainer を読み込まずに照合するための写し）
TRAINER_ARCHES = frozenset({"transformer", "lstm", "gru", "llama", "hybrid", "moe", "s4", "hyena", "rwkv", "retnet", "mamba", "xlstm", "mamba2", "ttt"})
GRAPH_FORMAT = "text-eater.graph"


# {"責務":{"_ordered_chain":"検査済みの直列の DSL から、入口から出口までの節の列を作る"},
#  "処理":["id から節への対応を作る","入次数 0 の節を入口として選ぶ","接続をたどって節の列を作る"],
#  "引数":{"dsl":"check_graph を通った DSL の辞書"},
#  "戻り値":{"節の列":"入口から出口へ並んだ節の辞書の列"},
#  "副作用":"なし",
#  "補足":"検査済みなので、入口は一つで循環は無い前提でたどる"}
def _ordered_chain(dsl):
    by_id = {node["id"]: node for node in dsl["nodes"]}
    next_of = {}
    has_incoming = set()
    for source, target in dsl["edges"]:
        next_of[source] = target
        has_incoming.add(target)
    # 入口は入ってくる接続が無い節（検査で一つだと確かめてある）
    entry = next(node_id for node_id in by_id if node_id not in has_incoming)
    chain = []
    current = entry
    while current is not None:
        chain.append(by_id[current])
        current = next_of.get(current)
    return chain


# {"責務":{"_block_params":"block 節の params から arch・n_head を取り出し、無ければ None を入れる"},
#  "処理":["params を辞書として読む","arch が既知の構造名かを確かめる","n_head が正の整数なら取り出す"],
#  "引数":{"node":"block の節の辞書"},
#  "戻り値":{"設定":"(arch, n_head) の組。n_head が無ければ None"},
#  "副作用":"なし",
#  "エラー":"arch が無い・未知の時は ValueError"}
def _block_params(node):
    params = node.get("params") or {}
    arch = params.get("arch")
    if arch not in TRAINER_ARCHES:
        raise ValueError(f"block 節 {node['id']} の arch が未知、または未対応です: {arch}")
    n_head = params.get("n_head")
    # bool は整数として扱わない（検査と同じ規則）
    if isinstance(n_head, bool) or not isinstance(n_head, int) or n_head <= 0:
        n_head = None
    return (arch, n_head)


# {"責務":{"_block_dim":"block 節の dim を正の整数として取り出す"},
#  "処理":["params の dim を読む","正の整数（bool を除く）でなければ ValueError にする"],
#  "引数":{"node":"block の節の辞書"},
#  "戻り値":{"dim":"正の整数の次元"},
#  "副作用":"なし",
#  "エラー":"dim が無い・正の整数でない時は ValueError を投げる"}
def _block_dim(node):
    params = node.get("params") or {}
    dim = params.get("dim")
    if isinstance(dim, bool) or not isinstance(dim, int) or dim <= 0:
        raise ValueError(f"block 節 {node['id']} の dim は正の整数である必要があります")
    return dim


# {"責務":{"compile_graph":"直列の DSL を検査し、trainer の cfg 辞書（arch・d_model・n_layer・n_head）を返す"},
#  "処理":["check_graph で検査し、問題があれば ValueError にする","format が想定の形式かを確かめる","鎖の順に節をたどる","入口が embed・出口が head であることを確かめる","中間の節の arch が全て同じかを確かめる（混在は G4 以降）","embed と block の dim から d_model を、block の数から n_layer を求める"],
#  "引数":{"dsl":"DSL の辞書（format・version・nodes・edges を持つ）"},
#  "戻り値":{"cfg":"trainer の cfg の一部の辞書（arch・d_model・n_layer を必ず含み、n_head は指定があった時だけ含む）"},
#  "副作用":"なし",
#  "エラー":"検査に通らない・形式が違う・構造の対応が取れない時は ValueError を投げる"}
def compile_graph(dsl):
    problems = check_graph(dsl)
    if problems:
        raise ValueError("DSL の検査に通りません: " + "; ".join(problems))
    if dsl.get("format") != GRAPH_FORMAT:
        raise ValueError(f"DSL の format は {GRAPH_FORMAT} である必要があります")

    chain = _ordered_chain(dsl)
    if chain[0].get("type") != "embed":
        raise ValueError("入口は embed である必要があります")
    # 規則 6: 出口は語彙の数を持つ head で終わる
    if chain[-1].get("type") != "head":
        raise ValueError("出口は head（語彙の数）である必要があります")

    blocks = [node for node in chain if node.get("type") == "block"]
    if not blocks:
        raise ValueError("block（構造の層）が一つもありません")
    # 中間の節は全て block（embed と head は入口と出口にしか置けない）
    for node in chain[1:-1]:
        if node.get("type") != "block":
            raise ValueError(f"中間の節は block である必要があります: {node['id']}")

    # 一つの cfg は一種類の arch しか表せないので、block の arch が揃っていることを確かめる
    parsed = [_block_params(node) for node in blocks]
    archs = {arch for arch, _ in parsed}
    if len(archs) != 1:
        raise ValueError(f"block の arch が混在しています（G4 以降で扱います）: {sorted(archs)}")
    arch = parsed[0][0]

    # d_model は block の dim から取る。dim が無い block は構造を決められないので拒否する
    dims = [_block_dim(node) for node in blocks]
    if len(set(dims)) != 1:
        raise ValueError(f"block の dim が揃っていません: {sorted(set(dims))}")
    d_model = dims[0]

    cfg = {"arch": arch, "d_model": d_model, "n_layer": len(blocks)}
    n_heads = [n_head for _, n_head in parsed if n_head is not None]
    if n_heads:
        cfg["n_head"] = n_heads[0]
    return cfg
