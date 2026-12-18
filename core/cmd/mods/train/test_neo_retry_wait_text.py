# 判断: 純粋関数。副作用なし。
import unittest

from neo_retry_wait_text import neo_retry_wait_text


class TestNeoRetryWaitText(unittest.TestCase):
    # 正常系: 整数の待ち秒を「N 秒後に再試行」にする
    def test_normal(self):
        self.assertEqual(neo_retry_wait_text(5), "5 秒後に再試行")
        self.assertEqual(neo_retry_wait_text(120), "120 秒後に再試行")

    # 境界: 0 秒は有効で、負の 1 は ValueError
    def test_boundary(self):
        self.assertEqual(neo_retry_wait_text(0), "0 秒後に再試行")
        with self.assertRaises(ValueError):
            neo_retry_wait_text(-1)

    # 型エラー: float・str・None・bool は TypeError
    def test_type_error(self):
        for bad in (1.5, "3", None, True, False):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_retry_wait_text(bad)


if __name__ == "__main__":
    unittest.main()
