# TAH の資源プラン（tah_resource_plan.plan の戻り値）を、利用者向けの日本語の文にする純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: MB は 1024 × 1024 で割り、format の ".1f" で小数 1 桁にする
# 判断: ok が False の時は「予算に収まりません。理由: 」に reason の原文を続ける 1 文にする
# 判断: 必須のキーは ok・window・key_bits・value_bits・predicted_bytes・reason の 6 つとする

_REQUIRED_KEYS = ("ok", "window", "key_bits", "value_bits", "predicted_bytes", "reason")
_MB = 1024 * 1024


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"plan_to_text":"資源プランの戻り値を、利用者向けの日本語の文（1 文）にする"},
#  "処理":["引数が辞書か確かめる","必須のキーが揃っているか確かめる","各項目の型と範囲を確かめる","ok が True なら、窓・精度・MB 換算の予測量を含む文を作る","ok が False なら、予算に収まらない旨と reason を含む文を作る"],
#  "引数":{"plan":"tah_resource_plan.plan の戻り値（ok・window・key_bits・value_bits・predicted_bytes・reason を持つ辞書）"},
#  "戻り値":"利用者向けの日本語の文（例: 窓 1024、キー 8 ビット、値 4 ビットで、予測 3.5 MB に収まります。）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"plan が辞書でない時、ok が bool でない時、window・key_bits・value_bits・predicted_bytes が整数でない時、reason が文字列でない時","ValueError":"必須のキーが無い時、window や key_bits や value_bits が 1 未満の時、predicted_bytes が負の時"},
#  "補足":["MB は 1024 × 1024 で割って小数 1 桁で表す","利用者に見せる文なので、内部の名前（ok など）は出さない"]}
def plan_to_text(plan):
    if not isinstance(plan, dict):
        raise TypeError("plan は辞書で指定してください")
    for key in _REQUIRED_KEYS:
        if key not in plan:
            raise ValueError("plan に " + key + " がありません")

    ok = plan["ok"]
    if not isinstance(ok, bool):
        raise TypeError("ok は真偽値で指定してください")

    window = plan["window"]
    key_bits = plan["key_bits"]
    value_bits = plan["value_bits"]
    predicted = plan["predicted_bytes"]
    if not _is_int(window):
        raise TypeError("window は整数で指定してください")
    if not _is_int(key_bits):
        raise TypeError("key_bits は整数で指定してください")
    if not _is_int(value_bits):
        raise TypeError("value_bits は整数で指定してください")
    if not _is_int(predicted):
        raise TypeError("predicted_bytes は整数で指定してください")

    if window < 1:
        raise ValueError("window は 1 以上で指定してください")
    if key_bits < 1:
        raise ValueError("key_bits は 1 以上で指定してください")
    if value_bits < 1:
        raise ValueError("value_bits は 1 以上で指定してください")
    if predicted < 0:
        raise ValueError("predicted_bytes は負でない値で指定してください")

    reason = plan["reason"]
    if not isinstance(reason, str):
        raise TypeError("reason は文字列で指定してください")

    # 予測量は MB に直し、小数 1 桁で表す
    mb_text = format(predicted / _MB, ".1f")

    if ok:
        return ("窓 " + str(window) + "、キー " + str(key_bits) + " ビット、値 "
                + str(value_bits) + " ビットで、予測 " + mb_text + " MB に収まります。")

    # 収まらない時は、理由を添えて利用者に伝える
    return "予算に収まりません。理由: " + reason
