# 既存の純粋関数 3 モジュール（因果性検査・ハードウェア判定・資源契約）を学習画面の操作として包む薄い層
# 各操作は dict で受けて dict で返す。学習もファイルも通信もしない
import causal_check
import hw_profile
import resource_contract_budget



# {"責務":"因果マスクの上三角が全て0かを検査し、結果を dict で返す","処理":["params が dict でなければ TypeError にする","matrix の欠落を ValueError にする","causal_check.check_causal_mask で判定する"],"引数":{"params":"{\"matrix\": 数値の二次元リスト（正方行列）}"},"戻り値":"{\"result\": 上三角が全て0なら True、それ以外は False}","エラー":"params が dict でなければ TypeError。matrix の欠落は ValueError（日本語）。matrix の形式不正は check_causal_mask の例外をそのまま送出"}
def run_causal_check(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 行列が無ければ検査できない
    if "matrix" not in params:
        raise ValueError("'matrix' がありません")
    return {"result": causal_check.check_causal_mask(params["matrix"])}


# {"責務":"ハードウェア辞書から区分・保持方式・説明を求め、結果を dict で返す","処理":["params が dict でなければ TypeError にする","profile の欠落を ValueError にする","hw_profile.parse_profile で検証・正規化する","tier・storage_mode・describe で判定と説明を求める"],"引数":{"params":"{\"profile\": {\"ram_gb\", \"vram_gb\", \"ssd_gb\", \"cpu_cores\" の任意の組み合わせ}}"},"戻り値":"{\"tier\": 区分の文字列, \"storage_mode\": 保持方式の文字列, \"description\": 一行説明}","エラー":"params が dict でなければ TypeError。profile の欠落は ValueError（日本語）。値の不正は parse_profile の例外をそのまま送出"}
def run_hw_profile(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # プロファイルが無ければ判定できない
    if "profile" not in params:
        raise ValueError("'profile' がありません")
    # 検証と正規化を済ませてから 3 つの判定に使う
    profile = hw_profile.parse_profile(params["profile"])
    return {
        "tier": hw_profile.tier(profile),
        "storage_mode": hw_profile.storage_mode(profile),
        "description": hw_profile.describe(profile),
    }


# {"責務":"資源契約と計測値を照合し、違反一覧と契約適合度を dict で返す","処理":["params が dict でなければ TypeError にする","contract と measured の欠落を ValueError にする","resource_contract_budget.make_contract で契約を作る","check_within で違反を求め、trade_score で点数を求める"],"引数":{"params":"{\"contract\": {\"max_seconds\", \"max_memory_gb\", \"min_accuracy\"}, \"measured\": {\"seconds\", \"memory_gb\", \"accuracy\"}}"},"戻り値":"{\"violations\": 違反メッセージのリスト, \"score\": 0 以上 1 以下の点数}","エラー":"params が dict でなければ TypeError。contract・measured の欠落は ValueError（日本語）。値の不正は既存関数の例外をそのまま送出"}
def run_resource_budget(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    for key in ("contract", "measured"):
        if key not in params:
            raise ValueError(f"'{key}' がありません")
    contract_src = params["contract"]
    # 契約は 3 つの項目を揃えて作る
    if not isinstance(contract_src, dict):
        raise TypeError("contract は dict にしてください")
    for key in ("max_seconds", "max_memory_gb", "min_accuracy"):
        if key not in contract_src:
            raise ValueError(f"'contract.{key}' がありません")
    contract = resource_contract_budget.make_contract(
        contract_src["max_seconds"],
        contract_src["max_memory_gb"],
        contract_src["min_accuracy"],
    )
    measured = params["measured"]
    return {
        "violations": resource_contract_budget.check_within(contract, measured),
        "score": resource_contract_budget.trade_score(measured, contract),
    }


# 学習画面の操作名と実行関数の対応表。登録はこの表を経由する
OPS = {
    "utility_causal_check": run_causal_check,
    "utility_hw_profile": run_hw_profile,
    "utility_resource_budget": run_resource_budget,
}
