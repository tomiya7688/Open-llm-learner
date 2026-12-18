import unittest

from neo_manifest_key_check_u8934 import neo_manifest_key_check_u8934


class NeoManifestKeyCheckU8934Test(unittest.TestCase):
    # 正常系: 必須キーが全部あれば ok

    def test_ok_when_all_required_keys_exist(self):
        manifest = {"name": "m", "version": 1, "hash": "x"}
        self.assertEqual(
            neo_manifest_key_check_u8934(manifest, ["name", "version"]),
            {"ok": True, "problems": []},
        )

    # 範囲境界: 空の必須キーは ok、足りないキーは名前順に列挙する

    def test_empty_required_list_is_ok(self):
        self.assertEqual(
            neo_manifest_key_check_u8934({}, []),
            {"ok": True, "problems": []},
        )

    def test_missing_keys_are_listed_in_name_order(self):
        result = neo_manifest_key_check_u8934({"name": "m"}, ["version", "hash", "name"])
        self.assertEqual(result["ok"], False)
        self.assertEqual(
            result["problems"],
            ["必須キーが不足: hash", "必須キーが不足: version"],
        )

    # 拒否系: 型違いを確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_manifest_key_check_u8934(["name"], ["name"])
        with self.assertRaises(TypeError):
            neo_manifest_key_check_u8934({}, "name")
        with self.assertRaises(TypeError):
            neo_manifest_key_check_u8934({}, ["name", 1])


if __name__ == "__main__":
    unittest.main()
