"""Issue #139 の純粋関数を、補助操作の辞書（OPS）から呼べるようにする薄いアダプタ。

入力の辞書からキーを取り出し、issue139_scan の関数へ渡すだけを行う。計算そのものは持たない。
"""

from issue139_scan import delta_update, selective_scan


# {"責務":"引数が dict であることを検査する","処理":["dict 以外を拒否する"],"引数":{"params":"補助操作へ渡された引数","操作名":"エラーメッセージに出す操作名"},"戻り値":"検査済みの dict","エラー":"TypeError: params が dict でない場合"}
def _require_dict(params, op_name):
    if not isinstance(params, dict):
        raise TypeError(f"{op_name} の params は dict である必要があります")
    return params


# {"責務":"必要なキーがすべて揃っているかを検査する","処理":["不足しているキーを集める","不足があれば不足一覧を含めてエラーにする"],"引数":{"params":"検査対象の dict","keys":"必要なキーの列","op_name":"エラーメッセージに出す操作名"},"戻り値":"なし","エラー":"ValueError: 必要なキーが一つでも不足している場合"}
def _require_keys(params, keys, op_name):
    missing = [key for key in keys if key not in params]
    if missing:
        raise ValueError(f"{op_name} に必要なキーがありません: {', '.join(missing)}")


# {"責務":"選択的スキャンの補助操作を実行する","処理":["params が dict かを確かめる","xs, decays, inputs の存在を確かめる","selective_scan へ値を渡す","結果を states のキーで包んで返す"],"引数":{"params":"xs, decays, inputs を持つ dict"},"戻り値":"{\"states\": h_t の list} の dict","エラー":"TypeError: params が dict でない場合 / ValueError: キー不足、または selective_scan の検査エラー"}
def run_selective_scan(params):
    checked = _require_dict(params, "utility_selective_scan")
    _require_keys(checked, ("xs", "decays", "inputs"), "utility_selective_scan")
    return {"states": selective_scan(checked["xs"], checked["decays"], checked["inputs"])}


# {"責務":"デルタ則更新の補助操作を実行する","処理":["params が dict かを確かめる","state, key, value, beta の存在を確かめる","delta_update へ値を渡す","結果を state のキーで包んで返す"],"引数":{"params":"state, key, value, beta を持つ dict（key と value は state と同じ長さのリスト）"},"戻り値":"{\"state\": 更新後の list} の dict","エラー":"TypeError: params が dict でない場合 / ValueError: キー不足、または delta_update の検査エラー"}
def run_delta_update(params):
    checked = _require_dict(params, "utility_delta_update")
    _require_keys(checked, ("state", "key", "value", "beta"), "utility_delta_update")
    updated = delta_update(checked["state"], checked["key"], checked["value"], checked["beta"])
    return {"state": updated}


# 補助操作の名前から実行関数への対応表。呼び出し側はこの表だけを参照する。
OPS = {
    "utility_selective_scan": run_selective_scan,
    "utility_delta_update": run_delta_update,
}
