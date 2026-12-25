# 既存の純粋な 3 モジュール（基本演算の連結・ハードウェア推薦・論理ゲートネット）を学習画面の操作として包む薄い層
# 各操作は dict で受けて dict で返す。学習もファイルも通信もしない
import op_provider
import preset_recommend_hw
import logic_gate_net


# {"責務":"基本演算の連結を検査し、問題が無ければ順に適用して結果を dict で返す","処理":["params が dict でなければ TypeError にする","names と value の欠落を ValueError にする","op_provider.make_default_registry で既定の演算を用意する","check_chain で連結を検査する","問題が無ければ run_chain で適用する"],"引数":{"params":"{\"names\": 演算名のリスト, \"value\": 最初の演算に渡す値}"},"戻り値":"{\"errors\": 問題の日本語メッセージのリスト, \"result\": 適用結果（問題があれば None）}","エラー":"params が dict でなければ TypeError。キーの欠落は ValueError（日本語）"}
def run_op_chain(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 連結と入力値の両方が無いと検査も適用もできない
    for key in ("names", "value"):
        if key not in params:
            raise ValueError(f"'{key}' がありません")
    registry = op_provider.make_default_registry()
    errors = registry.check_chain(params["names"])
    # 連結に問題があれば適用せず、結果は None にする
    result = None
    if not errors:
        result = registry.run_chain(params["names"], params["value"])
    return {"errors": errors, "result": result}


# {"責務":"論理やハードウェアの条件から、推薦するプリセットを dict で返す","処理":["params が dict でなければ TypeError にする","ram_gb・vram_gb・goal の欠落を ValueError にする","preset_recommend_hw.recommend で推薦を求める"],"引数":{"params":"{\"ram_gb\": メモリ容量（GB）, \"vram_gb\": GPU メモリ容量（GB）, \"goal\": 目的の名前}"},"戻り値":"recommend の結果（preset・reason・warnings を持つ dict）","エラー":"params が dict でなければ TypeError。キーの欠落や不正な値は ValueError（日本語）"}
def run_preset_hw(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 推薦に必要な 3 つの鍵を確かめる
    for key in ("ram_gb", "vram_gb", "goal"):
        if key not in params:
            raise ValueError(f"'{key}' がありません")
    return preset_recommend_hw.recommend(params["ram_gb"], params["vram_gb"], params["goal"])


# {"責務":"論理ゲートネットを組み立て、与えたビット列の出力を dict で返す","処理":["params が dict でなければ TypeError にする","n_inputs・layers・seed・bits の欠落を ValueError にする","LogicGateNet を作り seed で build する","bits を forward で評価する"],"引数":{"params":"{\"n_inputs\": 入力ビット数, \"layers\": 層ごとのゲート名リスト, \"seed\": 配線を決める種, \"bits\": 0/1 のリスト}"},"戻り値":"{\"output\": 最終層の出力（0/1 のリスト）}","エラー":"params が dict でなければ TypeError。キーの欠落や不正な値は ValueError（日本語）"}
def run_logic_gate(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 組み立てと評価に必要な 4 つの鍵を確かめる
    for key in ("n_inputs", "layers", "seed", "bits"):
        if key not in params:
            raise ValueError(f"'{key}' がありません")
    net = logic_gate_net.LogicGateNet(params["n_inputs"], params["layers"])
    net.build(params["seed"])
    return {"output": net.forward(params["bits"])}


# 学習画面の操作名と実行関数の対応表。名前は固定で、追加・変更時は試験も直す
OPS = {
    "utility_op_chain": run_op_chain,
    "utility_preset_hw": run_preset_hw,
    "utility_logic_gate": run_logic_gate,
}
