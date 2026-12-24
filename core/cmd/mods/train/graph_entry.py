# 学習の入口（train）に、任意の "graph"（JSON のノードグラフ）を接続する薄い変換（N203）。
# graph が無い要求は変えない。graph がある時は node_graph_compile.compile_graph で cfg に写し、構造の設定（arch・d_model・n_layer・n_head）を置き換える。
# 純粋な関数で、学習の起動や通信は行わない。
# {"責務":{"module":"学習の要求に含まれる任意の graph を、構造の設定へ変換して要求に入れる入口の接続"},
#  "処理":["graph が無い（または null）なら要求をそのまま返す","graph があれば compile_graph で cfg に写す","構造の設定を一度消して cfg の値で置き換え、graph の鍵は取り除く"],
#  "補足":"trainer.py の train から一行で呼ぶ。graph が無い時の挙動は従来どおり。"}
from node_graph_compile import compile_graph

GRAPH_KEY = "graph"
# compile_graph の結果で置き換える構造の設定の名前
STRUCTURE_KEYS = ("arch", "d_model", "n_layer", "n_head")


# {"責務":{"apply_graph_to_request":"学習の要求に graph があれば、compile_graph の結果で構造の設定を置き換えた新しい要求の辞書を返す"},
#  "処理":["要求が辞書でなければそのまま返す","graph が無い・null なら要求をそのまま返す","graph が辞書でなければ ValueError にする","compile_graph で cfg に写し、失敗は日本語の ValueError にする","要求の構造の設定を消し、cfg の値を入れ、graph の鍵を取り除いた新しい辞書を返す（元の要求は変えない）"],
#  "引数":{"req":"学習の要求の辞書（graph・arch・d_model・n_layer・n_head などを含みうる）"},
#  "戻り値":{"要求":"graph を構造の設定へ写した新しい要求の辞書。graph が無ければ元の要求そのもの"},
#  "副作用":"なし（元の要求の辞書は変更しない）",
#  "エラー":"graph が辞書でない・DSL の検査に通らない・形が不正な時は ValueError（日本語）を投げる。graph に n_head が無い時は要求の n_head も消す（既定値に任せる）"}
def apply_graph_to_request(req):
    if not isinstance(req, dict):
        return req
    if req.get(GRAPH_KEY) is None:
        return req
    graph = req[GRAPH_KEY]
    if not isinstance(graph, dict):
        raise ValueError("graph は JSON の辞書（ノードグラフ）である必要があります")
    try:
        cfg = compile_graph(graph)
    except ValueError as e:
        raise ValueError(f"graph の変換に失敗しました: {e}") from e
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"graph の形が不正です: {e}") from e
    # 構造の設定は graph の値で置き換える（graph に無い n_head は要求からも消す）
    new_req = {k: v for k, v in req.items() if k != GRAPH_KEY and k not in STRUCTURE_KEYS}
    new_req.update(cfg)
    return new_req
