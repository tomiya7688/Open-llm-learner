"""Issue #163 の分割索引と分割の大きさを assist_ops の操作として呼び出す薄いアダプタ。

params は dict で受け取り、必要なキーが無ければ ValueError を送出する。
計算本体は ngram_shard_index と ngram_shard_size に委ねる。
"""

from ngram_shard_index import build_index, lookup
from ngram_shard_size import propose_shard_size


# {"責務":"params が dict であることと必要キーの存在を検査する","処理":["params が dict かを確認する","必要キーが全て存在するかを確認する","不足があれば日本語のメッセージで ValueError を送出する"],"引数":{"params":"操作への入力辞書","keys":"必須キーのタプル"},"戻り値":"なし","エラー":"params が dict でない場合は TypeError、キーが不足する場合は ValueError"}
def _require_keys(params, keys):
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    missing = [k for k in keys if k not in params]
    if missing:
        raise ValueError("必要なキーがありません: " + ", ".join(missing))


# {"責務":"分割索引を作り、キーに対応する ID を取り出す操作を実行する","処理":["params に entries・key があるか検査する","build_index で索引を作る","lookup でキーの ID 列を求める","結果を ids キーの辞書で返す"],"引数":{"params":"entries（(キー, ID) の組のリスト）と key（検索するキー）を含む dict"},"戻り値":"{\"ids\": 対応する ID のリスト} の dict","エラー":"params が dict でない場合は TypeError、キーが不足する場合や値が不正な場合は ValueError"}
def run_shard_lookup(params):
    _require_keys(params, ("entries", "key"))
    index = build_index(params["entries"])
    return {"ids": lookup(index, params["key"])}


# {"責務":"長さの分布から分割の大きさを提案する操作を実行する","処理":["params に lengths・lower・upper・quantiles があるか検査する","propose_shard_size で提案を求める","結果を plan キーの辞書で返す"],"引数":{"params":"lengths・lower・upper・quantiles を含む dict"},"戻り値":"{\"plan\": {\"size\": 整数, \"candidates\": 整数のリスト}} の dict","エラー":"params が dict でない場合は TypeError、キーが不足する場合や値が不正な場合は ValueError または TypeError"}
def run_shard_size(params):
    _require_keys(params, ("lengths", "lower", "upper", "quantiles"))
    plan = propose_shard_size(
        params["lengths"],
        params["lower"],
        params["upper"],
        params["quantiles"],
    )
    return {"plan": plan}


# 操作名から実行関数への対応表（assist_ops の登録に使う）
OPS = {"utility_shard_lookup": run_shard_lookup, "utility_shard_size": run_shard_size}
