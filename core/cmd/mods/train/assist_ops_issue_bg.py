# 利用の傾向の集計（Issue #85）を、学習の要求の op として呼べるようにする入口。
# {"責務":"利用の傾向の集計を要求の辞書から呼べる op にまとめる。学習の状態や資源、ファイル、通信には触れない","処理":["要求の型と項目を検査する","usage_profile.profile に渡し、結果を辞書にして返す"],"引数":{"req":"要求の辞書（records と、任意の top）"},"戻り値":{"utility_usage_profile":"{\"profile\": 集計結果}"},"副作用":{"ファイル":"なし","通信":"なし。利用記録は引数と戻り値の中だけで扱う"},"エラー":"要求の型の誤りは TypeError、項目の欠落や値の誤りは ValueError（日本語）"}
import usage_profile


# {"責務":"要求の辞書から records と top を取り出して集計し、profile の辞書を返す","処理":["params が辞書かを確かめる","records の項目があるかを確かめる","top の項目が無ければ既定値 3 にする","usage_profile.profile で集計する"],"引数":{"params":"{\"records\": 利用記録の列, \"top\": 上位の件数（任意、既定値 3）}"},"戻り値":"{\"profile\": usage_profile.profile の戻り値}","副作用":"なし","エラー":"params が辞書でない時は TypeError、records が無い時は ValueError、値が不正な時は usage_profile の ValueError"}
def run_usage_profile(params):
    if not isinstance(params, dict):
        raise TypeError("要求は辞書で指定してください")
    if "records" not in params:
        raise ValueError("records の項目がありません")
    top = params.get("top", 3)
    return {"profile": usage_profile.profile(params["records"], top=top)}


# 要求の op 名から、呼ぶ関数への対応表。
OPS = {"utility_usage_profile": run_usage_profile}
