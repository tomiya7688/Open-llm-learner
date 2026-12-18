import unittest

from neo_cuda_available_label import cuda_available_label


# 試験: CUDA の有無の表示を確かめる
class TestCudaAvailableLabel(unittest.TestCase):
    # 正常系: True と False の表示
    def test_true_and_false(self):
        self.assertEqual(cuda_available_label(True), "CUDA 利用可")
        self.assertEqual(cuda_available_label(False), "CPU で実行")

    # 型エラー: bool 以外（int の 1 と 0、文字列、None）は TypeError
    def test_type_error(self):
        for value in (1, 0, "True", None, 1.0):
            with self.assertRaises(TypeError):
                cuda_available_label(value)


if __name__ == "__main__":
    unittest.main()
