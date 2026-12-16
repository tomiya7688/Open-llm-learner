# 使用量から電気代の見積もりを求める（U4603）。使用量、単価、基本料金を引数で受け取り、見積もり（円、切り捨て）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"電気の使用量と単価と基本料金から電気代の見積もりを円単位で求める"},
#  "処理":["_check_non_negative: 数値が 0 以上で有限か確かめる","power_bill_yen: 基本料金に使用量と単価の積を足し、円未満を切り捨てる"],
#  "補足":"切り捨ては小数点以下を捨てる（ROUND_FLOOR）。浮動小数の誤差を避けるため Decimal を使う。"}
from decimal import Decimal, ROUND_FLOOR


# {"責務":{"_check_non_negative":"値が数値で有限かつ 0 以上であることを確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","nan と無限大を拒否する","0 未満なら拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または負の時は ValueError"}
def _check_non_negative(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数で指定してください")
    if value < 0:
        raise ValueError(name + "は 0 以上で指定してください")
    return value


# {"責務":{"power_bill_yen":"基本料金に使用量と単価の積を足した電気代の見積もりを、円未満を切り捨てて返す"},
#  "処理":["使用量・単価・基本料金を 0 以上の数として確かめる","使用量と単価の積を求める","基本料金を足す","小数点以下を切り捨てて整数にする"],
#  "引数":{"usage_kwh":"使用量（kWh、0 以上）","unit_price_yen":"一 kWh の単価（円、0 以上）","base_fee_yen":"基本料金（円、0 以上）"},
#  "戻り値":{"yen":"電気代の見積もり（円、整数）"},
#  "エラー":"使用量・単価・基本料金のいずれかが負、数値でない、または有限でない時は ValueError"}
def power_bill_yen(usage_kwh, unit_price_yen, base_fee_yen):
    _check_non_negative(usage_kwh, "使用量")
    _check_non_negative(unit_price_yen, "単価")
    _check_non_negative(base_fee_yen, "基本料金")

    # 文字列経由で Decimal にして、浮動小数の誤差を避けながら計算する
    total = Decimal(repr(base_fee_yen)) + Decimal(repr(usage_kwh)) * Decimal(repr(unit_price_yen))

    # 円未満を切り捨てる
    return int(total.quantize(Decimal("1"), rounding=ROUND_FLOOR))
