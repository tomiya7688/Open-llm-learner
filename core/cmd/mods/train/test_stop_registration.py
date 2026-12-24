"""停止要求の登録と、ループの一歩ごとの停止の試験（N306）。

実際の学習はしない。学習の一歩（train_step など）だけを差し替え、ネットワークは使わない。
"""
import os
import shutil
import tempfile
import unittest
from unittest import mock

import diffusion_text
import ranker
import run_stop
import trainer


# {"責務":{"TestStopRegistration":"拡散と Task の学習が out_dir を登録し、停止要求で一歩だけ進んで止まることを確かめる"},
#  "処理":["一時フォルダを作り、終わったら消す","拡散・Task・未知の out_dir に対する request_stop の結果を見る","停止の印で偽のループが一歩で止まることを見る"],
#  "補足":"学習の一歩は差し替える。ファイルは一時フォルダにだけ書く"}
class TestStopRegistration(unittest.TestCase):

    # {"責務":{"setUp":"試験ごとに一時フォルダを作る"},"副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="stop_reg_")

    # {"責務":{"tearDown":"試験ごとに一時フォルダを消し、登録簿を空に戻す"},"副作用":{"ファイル":"一時フォルダを消す","メモリ":"登録簿を空にする"}}
    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)
        with run_stop.STOP_LOCK:
            run_stop.ACTIVE_RUNS.clear()

    # {"責務":{"test_diffusion_registered_stop_ends_after_one_step":"拡散の学習が登録され、一歩目の後の停止要求で一歩だけ進んで止まる"},
    #  "処理":["一歩目の train_step の中で request_stop を呼ぶ（登録された out_dir なので真になる）","steps を 5 にして train_run を呼ぶ","二歩目の先頭で停止を見て、一歩だけで止まることを確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_diffusion_registered_stop_ends_after_one_step(self):
        out_dir = os.path.join(self.root, "diff")
        calls = []

        # {"責務":{"fake_step":"一歩の代わり。一回目の中で停止要求を出し、損失の値だけを返す"},"引数":{"model":"モデル","optimizer":"最適化","tokens":"列","vocab":"語彙","gen":"乱数"},"戻り値":"損失（浮動小数）"}
        def fake_step(model, optimizer, tokens, vocab, gen):
            calls.append(1)
            if len(calls) == 1:
                self.assertTrue(trainer.request_stop(out_dir))  # 実行中の拡散は登録されているので真
            return 0.5

        with mock.patch.object(diffusion_text, "train_step", side_effect=fake_step):
            res = diffusion_text.train_run({"out_dir": out_dir, "tokens": [[1, 2, 3]], "vocab": 5,
                                            "context": 3, "steps": 5, "d_model": 8, "n_head": 2, "n_layer": 1})
        self.assertEqual(len(calls), 1)  # 一歩だけ進んで止まる
        self.assertTrue(res["stopped"])
        self.assertEqual(res["stopped_at_step"], 1)
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "model.pt")))  # 止めた時点の重みは残す

    # {"責務":{"test_task_registered_stop_ends_after_one_epoch":"Task の ranker 学習が登録され、一周目の後の停止要求で一周だけ進んで止まる"},
    #  "処理":["読込みを差し替えて二組の入力にする","一周目の中で _score を呼ぶ時（学習の中）に request_stop を呼ぶ","epochs を 5 にして ranker_train を呼び、一周だけで止まることを見る"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_task_registered_stop_ends_after_one_epoch(self):
        out_dir = os.path.join(self.root, "rank")
        real_score = ranker._score
        state = {"called": False}

        # {"責務":{"fake_score":"得点の計算。学習の中の最初の呼出しで停止要求を出してから、本物の得点を返す"},"引数":{"weights":"重み","bias":"切片","feat":"特徴"},"戻り値":"得点"}
        def fake_score(weights, bias, feat):
            if not state["called"]:
                state["called"] = True
                self.assertTrue(trainer.request_stop(out_dir))  # 学習の中の Task は登録されているので真
            return real_score(weights, bias, feat)

        with mock.patch.object(ranker, "_read_pairs", return_value=[("apple pie", "apple", 1), ("apple pie", "car", 0)]), \
                mock.patch.object(ranker, "_score", side_effect=fake_score):
            res = ranker.ranker_train({"dataset": "unused", "out_dir": out_dir, "epochs": 5})
        self.assertTrue(res["stopped"])
        self.assertEqual(res["stopped_at_step"], 1)  # 一周目の途中で印を見たが、一周は終えてから止まる
        self.assertTrue(os.path.isfile(os.path.join(out_dir, "ranker.json")))

    # {"責務":{"test_unknown_out_dir_is_not_accepted":"登録されていない out_dir への停止要求は偽を返し、次の学習へ持ち越さない"},
    #  "処理":["未知の out_dir で request_stop を呼び、偽を確かめる","学習を登録して終えた後も、同じ out_dir は偽になることを確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_unknown_out_dir_is_not_accepted(self):
        unknown = os.path.join(self.root, "never_started")
        self.assertFalse(trainer.request_stop(unknown))
        self.assertFalse(trainer.request_stop(""))
        self.assertFalse(trainer.request_stop(None))
        with run_stop.run_registered(unknown):
            self.assertTrue(trainer.request_stop(unknown))
        self.assertFalse(trainer.request_stop(unknown))  # 終わった学習の印は残さない

    # {"責務":{"test_fake_loop_stops_after_one_step":"停止の印が立つと、ループは次の一歩の前に止まる"},
    #  "処理":["登録して偽のループを回し、一歩目の後に停止要求を出す","二歩目の先頭で止まり、進んだ歩数が一つだけであることを確かめる"],
    #  "引数":{},"戻り値":{"なし":"試験の判定だけ"}}
    def test_fake_loop_stops_after_one_step(self):
        out_dir = os.path.join(self.root, "loop")
        steps_done = 0
        with run_stop.run_registered(out_dir):
            for _ in range(5):
                if run_stop.stop_requested():
                    break
                steps_done += 1
                trainer.request_stop(out_dir)
        self.assertEqual(steps_done, 1)


if __name__ == "__main__":
    unittest.main()
