import unittest

from neo_dataset_contract_version_text import neo_dataset_contract_version_text


class NeoDatasetContractVersionTextTest(unittest.TestCase):
    # 正常系: 版が「データ約束 vN」になることを確認する

    def test_version_text(self):
        self.assertEqual(neo_dataset_contract_version_text(3), "データ約束 v3")

    # 境界: 最小の版 1 は通り、0 は ValueError になることを確認する

    def test_minimum_version_boundary(self):
        self.assertEqual(neo_dataset_contract_version_text(1), "データ約束 v1")
        with self.assertRaises(ValueError):
            neo_dataset_contract_version_text(0)
        with self.assertRaises(ValueError):
            neo_dataset_contract_version_text(-1)

    # 型違い: int 以外（bool を含む）は TypeError になることを確認する

    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_contract_version_text(True)
        with self.assertRaises(TypeError):
            neo_dataset_contract_version_text(1.0)
        with self.assertRaises(TypeError):
            neo_dataset_contract_version_text("2")


if __name__ == "__main__":
    unittest.main()
