# power_bill（U4603）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"使用量と単価と基本料金から電気代の見積もりを求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from power_bill import power_bill_yen


class PowerBillYenTest(unittest.TestCase):
    # {"責務":{"PowerBillYenTest":"power_bill_yen の計算結果と拒否する入力を試験する"}}

    # 試験名: 基本料金に使用量と単価の積を足して切り捨てる
    def test_adds_base_fee_and_truncates(self):
        # 基本料金 1000 円 + 120 kWh × 30 円 = 4600 円
        self.assertEqual(power_bill_yen(120, 30, 1000), 4600)
        # 0.5 kWh × 31.7 円 = 15.85 円、基本料金 100 円を足して 115.85 円は 115 円に切り捨てる
        self.assertEqual(power_bill_yen(0.5, 31.7, 100), 115)
        # 使用量 0 の時は基本料金だけになる
        self.assertEqual(power_bill_yen(0, 30, 1000), 1000)

    # 使用量・単価・基本料金が負、bool、非有限の数は ValueError
    def test_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            power_bill_yen(-1, 30, 1000)
        with self.assertRaises(ValueError):
            power_bill_yen(10, -30, 1000)
        with self.assertRaises(ValueError):
            power_bill_yen(10, 30, -1)
        with self.assertRaises(ValueError):
            power_bill_yen(True, 30, 1000)
        with self.assertRaises(ValueError):
            power_bill_yen(float("inf"), 30, 1000)


if __name__ == "__main__":
    unittest.main()
