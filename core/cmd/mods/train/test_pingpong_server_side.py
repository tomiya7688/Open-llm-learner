# pingpong_server_side（U5510）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"卓球のサーブの側の計算、拒否する入力、結果の型と表示を試験する"}}
import unittest

from pingpong_server_side import pingpong_server_side


class PingpongServerSideTest(unittest.TestCase):
    # {"責務":{"PingpongServerSideTest":"pingpong_server_side の計算結果、拒否する入力、結果の型と表示を試験する"}}

    # 試験名: 20 未満は (n ÷ 2 の商) を 2 で割った余り、20 以上は (n − 20) を 2 で割った余り
    def test_server_side_formula(self):
        # 20 点未満: 0・1 点は 0、2・3 点は 1、4 点は 0
        self.assertEqual(pingpong_server_side(0), 0)
        self.assertEqual(pingpong_server_side(1), 0)
        self.assertEqual(pingpong_server_side(2), 1)
        self.assertEqual(pingpong_server_side(3), 1)
        self.assertEqual(pingpong_server_side(4), 0)
        # 19 点は (19 ÷ 2 の商 = 9) を 2 で割った余りで 1
        self.assertEqual(pingpong_server_side(19), 1)
        # 20 点以上: 20 点は 0、21 点は 1、59 点は 1、60 点は 0
        self.assertEqual(pingpong_server_side(20), 0)
        self.assertEqual(pingpong_server_side(21), 1)
        self.assertEqual(pingpong_server_side(59), 1)
        self.assertEqual(pingpong_server_side(60), 0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            pingpong_server_side(-1)
        with self.assertRaises(ValueError):
            pingpong_server_side(61)

    # 試験名: 整数でない入力は ValueError（真偽値も拒否する）
    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            pingpong_server_side("5")
        with self.assertRaises(ValueError):
            pingpong_server_side(5.0)
        with self.assertRaises(ValueError):
            pingpong_server_side(True)

    # 試験名: 結果は 0 か 1 の整数で、表示は「先攻」「後攻」の形
    def test_result_type_and_display(self):
        side = pingpong_server_side(21)
        self.assertIsInstance(side, int)
        self.assertIn(side, (0, 1))
        labels = {0: "先攻", 1: "後攻"}
        self.assertEqual(labels[side], "後攻")


if __name__ == "__main__":
    unittest.main()
