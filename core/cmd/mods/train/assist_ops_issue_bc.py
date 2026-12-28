# 回帰ゲート（retention_gate.check_retention）を、要求の op として呼べるようにする入口（Issue #88）。
# {"責務":{"assist_ops_issue_bc":"回帰ゲートの判定を、要求の辞書から呼べる op utility_retention_check にまとめる。学習の状態や資源には触れない"},
#  "処理":["要求が辞書かを確かめる","before・after・tolerance の欠落を確かめる","retention_gate.check_retention に渡し、結果を result として返す"],
#  "引数":{"params":"要求の辞書（before・after・tolerance は必須、rare は省略可）"},
#  "戻り値":"{\"result\": check_retention の結果の辞書}",
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":"辞書でない時は TypeError、欠落は ValueError（日本語）、値の誤りは retention_gate が出す ValueError"}
import retention_gate


# {"責務":{"run_retention_check":"要求の辞書から回帰ゲートの判定を行い、結果を辞書にして返す"},
#  "処理":["params が辞書かを確かめる","必須の項目（before・after・tolerance）が揃っているかを確かめる","rare が省略されていれば None にする","check_retention を呼び、結果を result に入れて返す"],
#  "引数":{"params":"要求の辞書（before・after・tolerance・rare）"},
#  "戻り値":"{\"result\": 判定結果の辞書}",
#  "副作用":"なし",
#  "エラー":"params が辞書でない時は TypeError、必須項目の欠落は ValueError（日本語）"}
def run_retention_check(params):
    if not isinstance(params, dict):
        raise TypeError("params は辞書で指定してください")
    # 必須項目が無い時は、どの項目が無いかを日本語で伝える
    missing = [key for key in ("before", "after", "tolerance") if key not in params]
    if missing:
        raise ValueError(f"必須項目がありません: {', '.join(missing)}")
    result = retention_gate.check_retention(
        params["before"],
        params["after"],
        params["tolerance"],
        params.get("rare"),
    )
    return {"result": result}


# 利用者の op 名から実装への対応。学習の要求の許可リストとは別に、この入口だけで使う。
OPS = {"utility_retention_check": run_retention_check}
