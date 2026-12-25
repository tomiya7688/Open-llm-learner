# Host Resource Governor（Issue #51）の判定関数を、要求の辞書から呼べる op にまとめる入口。資源の値は要求の中のデータとして受け取る。
# {"責務":"resource_governor.decide を utility_resource_decide という op として公開する。実際の資源や実行中のタスクには触れない",
#  "処理":["要求が辞書かを確かめる","tasks と budget の項目が揃っているかを確かめる","decide に渡し、結果を decision として返す"],
#  "引数":{"params":"要求の辞書。tasks（タスクの list）と budget（予算の辞書）を持つ"},
#  "戻り値":"辞書 {decision: decide の結果（run・pause・reason）}",
#  "副作用":"なし。ファイル・通信・プロセスには触れない",
#  "エラー":"params が辞書でない時は TypeError。項目が無い時や値が不正な時は ValueError（日本語）"}
import resource_governor


# {"責務":"要求の辞書から資源の判定を行い、decision を返す",
#  "処理":["params が辞書かを確かめる","tasks と budget が無ければ ValueError にする","resource_governor.decide に渡して結果を包む"],
#  "引数":{"params":"tasks と budget を持つ要求の辞書"},
#  "戻り値":"辞書 {decision: 判定の結果}",
#  "副作用":"なし",
#  "エラー":"params が辞書でない時は TypeError。項目の欠落や値の不正は ValueError"}
def run_resource_decide(params):
    if not isinstance(params, dict):
        raise TypeError("params は辞書で指定してください")
    for key in ("tasks", "budget"):
        if key not in params:
            raise ValueError("要求に " + key + " がありません")
    decision = resource_governor.decide(params["tasks"], params["budget"])
    return {"decision": decision}


# 利用できる op の対応表。キーは op の名前、値は処理の関数。
OPS = {"utility_resource_decide": run_resource_decide}
