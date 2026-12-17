# neo_tag_check の試験。正常なタグ、件数・長さ・重複・非 str の問題報告、list 以外の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_tag_check import check_tags


# {"責務":{"CheckTagsTest":"check_tags の合否判定、各種の問題の報告、list 以外の拒否を確かめる"},
#  "処理":["正しいタグの一覧が ok になるか確かめる","件数の超過・文字数の範囲外・重複を problems に入れるか確かめる","str でない要素を例外にせず problems に入れるか確かめる","list 以外の入力を拒否するか確かめる"]}
class CheckTagsTest(unittest.TestCase):
    # 正常: 件数上限ちょうどの正しいタグは ok になり、problems は空
    def test_valid_ten_tags(self):
        tags = [f"tag{i}" for i in range(10)]
        self.assertEqual(check_tags(tags), {"ok": True, "problems": []})

    # 正常: 空のリストは ok になる
    def test_empty_list_ok(self):
        self.assertEqual(check_tags([]), {"ok": True, "problems": []})

    # 拒否（問題として報告）: 11 件は件数超過として problems に入り、例外にはならない
    def test_too_many_tags_reported(self):
        result = check_tags([f"t{i}" for i in range(11)])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("最大 10 件", result["problems"][0])

    # 拒否（問題として報告）: 空文字・21 文字・重複・非 str はそれぞれ problems に入る
    def test_element_problems_reported(self):
        result = check_tags(["", "a" * 21, "dup", "dup", 3])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 4)
        self.assertIn("0 番目", result["problems"][0])
        self.assertIn("1 番目", result["problems"][1])
        self.assertIn("重複", result["problems"][2])
        self.assertIn("4 番目", result["problems"][3])

    # 拒否（問題として報告）: 同じ重複を 3 回入れても、重複の報告は 1 回だけ
    def test_duplicate_reported_once(self):
        result = check_tags(["x", "x", "x"])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 拒否: list でない入力（tuple・None・str）は TypeError
    def test_non_list_rejected(self):
        with self.assertRaises(TypeError):
            check_tags(("a", "b"))
        with self.assertRaises(TypeError):
            check_tags(None)
        with self.assertRaises(TypeError):
            check_tags("abc")


if __name__ == "__main__":
    unittest.main()
