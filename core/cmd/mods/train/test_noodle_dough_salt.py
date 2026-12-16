# noodle_dough_salt（U4825）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"塩の量の計算、割合の範囲、粉の重さ 0 の扱い、不正な入力の拒否を試験する"}}
import unittest

from noodle_dough_salt import noodle_dough_salt


class NoodleDoughSaltTest(unittest.TestCase):
    # {"責務":{"NoodleDoughSaltTest":"noodle_dough_salt の計算結果と拒否する入力を試験する"}}

    # 粉の重さに割合を掛けて、グラムで返す
    def test_multiplies_flour_by_percent(self):
        # 500 グラムの 2 パーセントは 10 グラム
        self.assertEqual(noodle_dough_salt(500, 2), 10.0)

    # 割合が 0 以上 10 以下の範囲の外なら拒否する
    def test_rejects_percent_out_of_range(self):
        with self.assertRaises(ValueError):
            noodle_dough_salt(500, -0.1)
        with self.assertRaises(ValueError):
            noodle_dough_salt(500, 10.5)

    # 割合の範囲の両端（0 と 10）は受け付ける
    def test_accepts_percent_boundaries(self):
        self.assertEqual(noodle_dough_salt(200, 0), 0.0)
        self.assertEqual(noodle_dough_salt(200, 10), 20.0)

    # 粉の重さ 0 は 0 を返し、負の重さは拒否する
    def test_zero_flour_and_negative_flour(self):
        self.assertEqual(noodle_dough_salt(0, 2), 0.0)
        with self.assertRaises(ValueError):
            noodle_dough_salt(-1, 2)


if __name__ == "__main__":
    unittest.main()
