#!/usr/bin/env python3
# 学習の要求の preset が夜間の組以外（用途プリセットの ID など）のとき、要求を変えずに通すことを確かめる。
# {"責務":{"module":"用途プリセットの preset と衝突しないことの試験（夜間の組は review_preset で選ぶ）"}}
import unittest

import trainer


# {"責務":{"PassthroughTest":"用途プリセットの ID が学習の要求に入っても拒否されないことを確かめる"}}
class PassthroughTest(unittest.TestCase):
    # {"責務":{"test_other_preset_is_untouched":"夜間の組以外の preset は要求をそのまま返す"},"処理":["用途の ID を preset に入れて渡す","返り値が同じ辞書であることを確かめる"]}
    def test_other_preset_is_untouched(self):
        req = {"preset": "some-use-case-id", "dataset": "d", "out_dir": "o"}
        self.assertEqual(trainer.expand_night_preset(req), req)

    # {"責務":{"test_no_preset_is_untouched":"preset が無い要求は従来どおり変わらない"}}
    def test_no_preset_is_untouched(self):
        req = {"dataset": "d", "out_dir": "o"}
        self.assertEqual(trainer.expand_night_preset(req), req)

    # {"責務":{"test_night_preset_is_expanded":"夜間の組の名前は時間枠の既定を入れる"}}
    def test_night_preset_is_expanded(self):
        import night_review
        req = {"review_preset": night_review.PRESET_NAME, "dataset": "d", "out_dir": "o"}
        out = trainer.expand_night_preset(req)
        self.assertIn("time_window", out)


if __name__ == "__main__":
    unittest.main()
