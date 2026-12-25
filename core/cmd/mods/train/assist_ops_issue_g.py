# 学習の step 予算の配分（Issue #153）を、要求の辞書から呼べる op として登録する入口。学習の状態や資源には触れない。
# {"責務":{"モジュール":"budget_alloc の配分関数を、要求の辞書から呼べる op（utility_budget_alloc）にまとめる"},
#  "処理":["要求が dict かを確かめる","必要な項目（total・weights）の有無を確かめる","budget_alloc.allocate と share_report に渡し、結果を辞書にして返す"],
#  "引数":{"params":"要求の辞書（total・weights は必須、floor は任意で既定 0）"},
#  "戻り値":{"run_budget_alloc":"parts（配分の step 数の list）と shares（割合の list）を持つ辞書"},
#  "副作用":{"ファイル":"なし","通信":"なし","状態":"なし"},
#  "エラー":"params が dict でなければ TypeError、項目の不足や値の誤りは ValueError（日本語）"}
import budget_alloc


# {"責務":{"run_budget_alloc":"step 予算の配分を要求の辞書から行い、配分と割合を返す"},
#  "処理":["params が dict かを確かめる","total と weights の有無を確かめ、無ければ ValueError にする","floor が無ければ 0 にする","budget_alloc.allocate で配分し、share_report で割合を出す"],
#  "引数":{"params":"{\"total\": 総 step 数, \"weights\": 重みの列, \"floor\": 任意の下限}"},
#  "戻り値":{"parts":"配分の step 数の list","shares":"割合の list（小数第4位）"},
#  "副作用":"なし",
#  "エラー":"params が dict でない時は TypeError。必須項目の不足は ValueError。配分の値の誤りは budget_alloc の ValueError をそのまま伝える"}
def run_budget_alloc(params):
    if not isinstance(params, dict):
        raise TypeError("要求は辞書（dict）で指定してください")
    # 必須の項目が無ければ、どの項目が足りないかを日本語で伝える
    for key in ("total", "weights"):
        if key not in params:
            raise ValueError(f"{key} は必須です")
    floor = params.get("floor", 0)
    parts = budget_alloc.allocate(params["total"], params["weights"], floor)
    return {"parts": parts, "shares": budget_alloc.share_report(parts)}


# 要求の op 名と処理の対応（補助機能の登録表）
OPS = {"utility_budget_alloc": run_budget_alloc}
