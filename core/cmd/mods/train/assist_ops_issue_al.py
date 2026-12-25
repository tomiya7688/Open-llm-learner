# preset_expand の純粋関数を学習画面の操作（utility_*）として呼び出す薄い層
# 各操作は dict で受けて dict で返す。ファイルの読み書き・学習・実行は行わない
from preset_expand import expand_preset, topo_order


# {"責務":"params が dict であることと必要キーの存在を検査する","処理":["params が dict かを確認する","必要キーが全て存在するかを確認する","不足があれば日本語のメッセージで ValueError を送出する"],"引数":{"params":"操作への入力辞書","keys":"必須キーのタプル"},"戻り値":"なし","エラー":"params が dict でない場合は TypeError、キーが不足する場合は ValueError"}
def _require_keys(params, keys):
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    missing = [k for k in keys if k not in params]
    if missing:
        raise ValueError("必要なキーがありません: " + ", ".join(missing))


# {"責務":"プリセットを検証して展開し、展開結果を dict で返す","処理":["params が dict かと preset キーの存在を検査する","expand_preset でプリセットを展開する"],"引数":{"params":"{\"preset\": validate_preset と同じ形式の dict}"},"戻り値":"{\"expanded\": {\"project_files\": 並べ替えた path のリスト, \"agents\": エージェント id のリスト}}","エラー":"params が dict でなければ TypeError。preset の欠落は ValueError（日本語）。プリセットの問題は expand_preset の ValueError をそのまま送出"}
def run_preset_expand(params):
    _require_keys(params, ("preset",))
    return {"expanded": expand_preset(params["preset"])}


# {"責務":"ノードと依存辺から実行順を求め、順序を dict で返す","処理":["params が dict かと nodes・edges の存在を検査する","edges の各要素を (a, b) の tuple に変換する（二要素でなければ ValueError）","topo_order で順序を求める"],"引数":{"params":"{\"nodes\": 文字列のリスト, \"edges\": 二要素リストのリスト（[a, b] は a が b より前）}"},"戻り値":"{\"order\": ノード名のリスト（実行順）}","エラー":"params が dict でなければ TypeError。nodes・edges の欠落や形式の誤りは ValueError（日本語）。循環と未知ノードは topo_order の ValueError をそのまま送出"}
def run_flow_order(params):
    _require_keys(params, ("nodes", "edges"))
    edges = params["edges"]
    # 各辺は二要素のリストで受けてから tuple にそろえる
    if not isinstance(edges, list):
        raise ValueError("edges はリストである必要があります")
    pairs = []
    for edge in edges:
        if not isinstance(edge, list) or len(edge) != 2:
            raise ValueError("edges の各要素は [a, b] の二要素である必要があります")
        pairs.append((edge[0], edge[1]))
    return {"order": topo_order(params["nodes"], pairs)}


# 学習画面から呼ばれる操作の名前と関数の対応表
OPS = {
    "utility_preset_expand": run_preset_expand,
    "utility_flow_order": run_flow_order,
}
