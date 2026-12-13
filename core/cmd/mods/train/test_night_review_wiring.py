#!/usr/bin/env python3
# 夜間コードレビューの組の配線の試験（U980・N7）。組を学習の要求とエージェントの設定に接続し、組を選んだ時だけ効くことを確かめる。
# {"責務":{"module":"trainer.expand_night_preset と trainer.train の入口、agent_config.load_config の組の展開を確かめる（学習は走らせない）"},
#  "処理":["組を選ぶと既定の時間枠が要求に入ることを確かめる","明示の時間枠と資源の区分が上書きされないことを確かめる","組が無い要求は変わらないことを確かめる","未知の組は学習の前に拒否することを確かめる","エージェントの設定で、目標が無い時だけ既定の目標を入れることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに設定を書く（終わりに消す）","外部":"なし（学習・LLM・ネットワークは使わない）"}}
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_config  # noqa: E402
import night_review  # noqa: E402
import trainer  # noqa: E402

# 資源の区分を明示して、機器の検知（hardware.detect）を呼ばないようにする（試験を固定にする）
RM = {"idle_threads": 2, "busy_threads": 2}
REQ = {"out_dir": "unused_out", "model_dir": "m", "max_steps": 3, "resource_modes": RM}  # 組を選ばない要求の例


class NightReviewWiringTest(unittest.TestCase):
    # {"責務":{"NightReviewWiringTest":"学習の入口とエージェントの設定への組の配線を確かめる"},
    #  "処理":["一時フォルダを用意する（エージェントの設定ファイル用）"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"エージェントの設定ファイル用の一時フォルダを作る"},"処理":["一時フォルダを作る"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _write_cfg(self, obj):
        # {"責務":{"_write_cfg":"設定の辞書を JSON の一時ファイルに書き、そのパスを返す"},"処理":["JSON を書く"],"引数":{"obj":"設定の辞書"},"戻り値":{"path":"ファイルのパス（文字列）"},"副作用":{"ファイル":"一時フォルダに書く"}}
        path = self.root / "agent.json"
        path.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
        return str(path)

    # {"責務":{"test_preset_adds_default_window":"学習の要求で組を選ぶと、既定の時間枠（22:00〜07:00）が入ることを確かめる"},
    #  "処理":["preset を付けた要求を展開する","time_window が既定の値になり、preset が残らないことを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"既定の時間枠が入らない時"}}
    def test_preset_adds_default_window(self):
        req = dict(REQ, review_preset=night_review.PRESET_NAME)
        out = trainer.expand_night_preset(req)
        self.assertEqual(out["time_window"], {"start": "22:00", "end": "07:00"})
        self.assertNotIn("review_preset", out)
        self.assertEqual(req["review_preset"], night_review.PRESET_NAME)  # 元の要求は変えない

    # {"責務":{"test_explicit_values_win":"利用者が時間枠と資源の区分を指定した時は、その値を上書きしないことを確かめる"},
    #  "処理":["時間枠と資源の区分を指定して展開する","指定した値がそのまま残ることを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"明示の値が上書きされた時"}}
    def test_explicit_values_win(self):
        win = {"start": "23:00", "end": "06:00", "weekdays": [0, 1]}
        rm = {"idle_threads": 1, "busy_threads": 1}
        req = dict(REQ, review_preset=night_review.PRESET_NAME, time_window=win, resource_modes=rm)
        out = trainer.expand_night_preset(req)
        self.assertEqual(out["time_window"], win)
        self.assertEqual(out["resource_modes"], rm)

    # {"責務":{"test_without_preset_is_unchanged":"組の無い要求は、展開の前後で変わらず、同じ辞書が返ることを確かめる"},
    #  "処理":["preset の無い要求と preset が null の要求を展開する","同じ辞書が返り、内容が変わらないことを確かめる","time_window が増えていないことを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"従来の要求が変わった時"}}
    def test_without_preset_is_unchanged(self):
        for req in (dict(REQ), dict(REQ, review_preset=None)):
            with self.subTest(req=req):
                before = copy.deepcopy(req)
                out = trainer.expand_night_preset(req)
                self.assertIs(out, req)  # 同じ辞書をそのまま返す
                self.assertEqual(out, before)
                self.assertNotIn("time_window", out)

    # {"責務":{"test_unknown_preset_is_rejected_before_training":"未知の組は、学習の入口（train）で学習を始める前に入力の誤りとして拒否されることを確かめる"},
    #  "処理":["未知の組名の要求を展開すると InputError になることを確かめる","train に同じ要求を渡すと、学習を始める前に InputError になることを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"未知の組が通った時"}}
    def test_unknown_preset_is_rejected_before_training(self):
        for name in ("未知の組", "", 1):
            with self.subTest(name=name):
                req = dict(REQ, review_preset=name)
                with self.assertRaises(trainer.InputError):
                    trainer.expand_night_preset(req)
                with self.assertRaises(trainer.InputError):
                    trainer.train(req)  # 学習の前に拒否する（out_dir は作られない）

    # {"責務":{"test_agent_default_goal_only_when_missing":"エージェントの設定で組を選ぶと、目標が無い時だけ既定の目標が入り、既存の目標は上書きされないことを確かめる"},
    #  "処理":["目標の無い設定（組あり）を読み、既定の目標が入ることを確かめる","目標のある設定（組あり）を読み、利用者の目標が残ることを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"既定の目標が入らない・上書きされた時"}}
    def test_agent_default_goal_only_when_missing(self):
        base = {"model_dir": "m"}
        req = agent_config.load_config(self._write_cfg(dict(base, review_preset=night_review.PRESET_NAME)))
        self.assertEqual(req["goal"], night_review.AGENT_GOAL)
        self.assertNotIn("review_preset", req)
        req = agent_config.load_config(self._write_cfg(dict(base, goal="利用者の目標", review_preset=night_review.PRESET_NAME)))
        self.assertEqual(req["goal"], "利用者の目標")

    # {"責務":{"test_agent_without_preset_is_unchanged":"組の無いエージェントの設定は従来どおり、目標が無いと拒否されることを確かめる"},
    #  "処理":["組も目標も無い設定を読み、ValueError になることを確かめる","目標のある設定は従来どおり読めることを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"従来の挙動が変わった時"}}
    def test_agent_without_preset_is_unchanged(self):
        with self.assertRaises(ValueError):
            agent_config.load_config(self._write_cfg({"model_dir": "m"}))
        req = agent_config.load_config(self._write_cfg({"model_dir": "m", "goal": "目標"}))
        self.assertEqual(req["goal"], "目標")
        self.assertNotEqual(req["goal"], night_review.AGENT_GOAL)

    # {"責務":{"test_agent_unknown_preset_is_rejected":"エージェントの設定で未知の組の名前は拒否されることを確かめる"},
    #  "処理":["未知の組名の設定を読み、ValueError になることを確かめる"],
    #  "引数":[],"戻り値":[],"エラー":{"AssertionError":"未知の組が通った時"}}
    def test_agent_unknown_preset_is_rejected(self):
        with self.assertRaises(ValueError):
            agent_config.load_config(self._write_cfg({"model_dir": "m", "review_preset": "未知の組"}))


if __name__ == "__main__":
    unittest.main()
