# PyTorch checkpoint の安全検査（Issue #67）を、要求の辞書から呼べる op として公開する入口。
# 検査は pt_safe_rules の純粋な関数に任せ、ここでは要求の形を確かめて結果をまとめるだけにする。
import pt_safe_rules


# {"責務":{"run_pt_safe_check":"命令の列と zip の名前の列を受け取り、二つの検査結果をまとめて返す"},
#  "処理":["要求が dict か確かめる","ops と names が揃っているか確かめる","pt_safe_rules.check_ops と check_zip_names に渡す","二つの結果を一つの dict にして返す"],
#  "引数":{"params":"{\"ops\": 命令の列, \"names\": zip の名前の列}"},
#  "戻り値":"{\"ops_result\": check_ops の結果, \"zip_result\": check_zip_names の結果}",
#  "副作用":"なし。ファイルは開かず、unpickle もしない",
#  "エラー":"params が dict でない時は TypeError。必要な項目が無い時や型が違う時は ValueError（日本語）"}
def run_pt_safe_check(params):
    # 要求の辞書そのものを確かめる
    if not isinstance(params, dict):
        raise TypeError("要求（params）は dict で渡してください")
    # 必要な項目が両方そろっているかを確かめる
    if "ops" not in params:
        raise ValueError("要求に ops がありません")
    if "names" not in params:
        raise ValueError("要求に names がありません")
    # 型の検査は pt_safe_rules 側に任せ、その ValueError をそのまま返す
    return {
        "ops_result": pt_safe_rules.check_ops(params["ops"]),
        "zip_result": pt_safe_rules.check_zip_names(params["names"]),
    }


# 利用可能な op の一覧。キーが op 名、値が処理の関数。
OPS = {"utility_pt_safe_check": run_pt_safe_check}
