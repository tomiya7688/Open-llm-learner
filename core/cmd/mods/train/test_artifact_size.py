# 検索系の成果物の大きさの上限の試験。上限を超える成果物を読む前に拒否し、普通の大きさは読めることを確かめる。
# {"責務":{"module":"read_artifact_text の上限と、検索系の読込みが上限を使うことを確かめる"},
#  "処理":["上限より小さいファイルを読めることを確かめる","上限を超えるファイルを拒否することを確かめる（疎なファイルで大きさだけを作る）","bm25 と ranker の読込みがこの関数を使うことを確かめる"]}
import os
import tempfile
import unittest

import artifact_size


class ArtifactSizeTest(unittest.TestCase):
    # {"責務":{"ArtifactSizeTest":"成果物の大きさの上限を確かめる"}}

    def test_small_file_is_read(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "a.json")
        with open(p, "w", encoding="utf-8") as f:
            f.write('{"x": "猫"}')
        self.assertEqual(artifact_size.read_artifact_text(p), '{"x": "猫"}')

    def test_oversized_file_is_refused_before_reading(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "big.json")
        with open(p, "wb") as f:
            f.truncate(artifact_size.MAX_ARTIFACT_BYTES + 1)
        with self.assertRaises(ValueError):
            artifact_size.read_artifact_text(p)

    def test_search_loaders_use_the_size_check(self):
        import bm25
        import ranker
        import rule_recipe
        for mod, name in [(bm25, "bm25.json"), (ranker, "ranker.json"), (rule_recipe, "rule.json")]:
            d = tempfile.mkdtemp()
            with open(os.path.join(d, name), "wb") as f:
                f.truncate(artifact_size.MAX_ARTIFACT_BYTES + 1)
            with self.subTest(module=mod.__name__), self.assertRaises(ValueError):
                mod._load(d)


if __name__ == "__main__":
    unittest.main()
