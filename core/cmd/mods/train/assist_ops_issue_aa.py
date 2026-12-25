"""Issue #141 の純粋関数を assist_ops の操作として呼び出す薄いアダプタ。

params は dict で受け取り、必要なキーが無ければ ValueError を送出する。
計算本体は issue141_inftime に委ねる。
"""

from issue141_inftime import ema_update, write_memory


# {"責務":"params が dict であることと必要キーの存在を検査する","処理":["params が dict かを確認する","必要キーが全て存在するかを確認する","不足があれば日本語のメッセージで ValueError を送出する"],"引数":{"params":"操作への入力辞書","keys":"必須キーのタプル"},"戻り値":"なし","エラー":"params が dict でない場合は TypeError、キーが不足する場合は ValueError"}
def _require_keys(params, keys):
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    missing = [k for k in keys if k not in params]
    if missing:
        raise ValueError("必要なキーがありません: " + ", ".join(missing))


# {"責務":"EMA の1ステップ更新を操作として実行する","処理":["params に state・x・rate があるか検査する","ema_update で状態を更新する","結果を state キーの辞書で返す"],"引数":{"params":"state（現在値）・x（観測値）・rate（更新率）を含む dict"},"戻り値":"{\"state\": 更新後の値} の dict","エラー":"params が dict でない場合は TypeError、キーが不足する場合や値が不正な場合は ValueError"}
def run_ema(params):
    _require_keys(params, ("state", "x", "rate"))
    updated = ema_update(params["state"], params["x"], params["rate"])
    return {"state": updated}


# {"責務":"辞書メモリへの書き込みを操作として実行する","処理":["params に memory・key・value・capacity があるか検査する","write_memory で新しい辞書を作る","結果を memory キーの辞書で返す"],"引数":{"params":"memory（辞書）・key・value・capacity（1以上の int）を含む dict"},"戻り値":"{\"memory\": 書き込み後の辞書} の dict","エラー":"params が dict でない場合は TypeError、キーが不足する場合や値が不正な場合は ValueError または TypeError"}
def run_memory_write(params):
    _require_keys(params, ("memory", "key", "value", "capacity"))
    updated = write_memory(params["memory"], params["key"], params["value"], params["capacity"])
    return {"memory": updated}


# 操作名から実行関数への対応表（assist_ops の登録に使う）
OPS = {"utility_ema": run_ema, "utility_memory_write": run_memory_write}
