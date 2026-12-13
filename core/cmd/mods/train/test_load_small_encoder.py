#!/usr/bin/env python3
# 蒸留の生徒 small_encoder の成果物を trainer.load_model で読む試験（U901）。
# {"責務":{"LoadSmallEncoderTest":"small_encoder の保存と読込みの往復、既存の種類の読込みの回帰、壊れた成果物の拒否を確かめる"},
#  "処理":["教師を学習し、small_encoder の生徒を蒸留して保存する","load_model で読み、保存した重みから組んだ符号化器と出力が一致することを見る","既存の種類（transformer・gru・lstm・ssm・llama・hybrid）を保存して読み直す","壊れた成果物（設定の語彙・重みの欠け・構造の違い）を InputError で拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distill  # noqa: E402
import trainer  # noqa: E402

TEACHER = {"arch": "transformer", "d_model": 32, "n_layer": 2, "n_head": 2, "context": 16,
           "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 30}
STUDENT = {"arch": "small_encoder", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 16,
           "steps": 20, "lr": 0.01, "seed": 0, "device": "cpu"}
PROBE = torch.tensor([[1, 2, 3, 4, 5]])


# {"責務":{"save_plain":"既存の種類の生徒を、config.json と model.pt の形で手で保存する"},
#  "処理":["バイト語彙（統合なし）の設定を書く","モデルの重みを model.pt に書く"],
#  "引数":{"out":"保存先のフォルダ","arch":"種類","model":"保存するモデル"},
#  "戻り値":{"なし":"out にファイルを書く"},"副作用":{"ファイル":"out に config.json と model.pt を書く"}}
def save_plain(out, arch, model):
    out.mkdir(parents=True, exist_ok=True)
    config = {"format": "open-llm-learner.language-model", "arch": arch, "d_model": 16, "n_layer": 1,
              "n_head": 2, "context": 16, "vocab_size": trainer.VOCAB, "vocab_merges": 0}
    (out / "config.json").write_text(json.dumps(config), encoding="utf-8")
    torch.save(model.state_dict(), out / "model.pt")


class LoadSmallEncoderTest(unittest.TestCase):
    # {"責務":{"LoadSmallEncoderTest":"small_encoder の成果物を読む試験"},"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに教師とデータを作り、small_encoder の生徒を蒸留して保存する"},"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 60, encoding="utf-8")
        self.teacher = self.root / "teacher"
        trainer.train({**TEACHER, "dataset": str(self.data), "out_dir": str(self.teacher)})
        self.student = self.root / "student"
        distill.distill({**STUDENT, "teacher_dir": str(self.teacher), "out_dir": str(self.student),
                         "dataset": str(self.data)})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_saved_small_encoder_loads_with_same_output(self):
        # {"責務":{"test_saved_small_encoder_loads_with_same_output":"保存した重みから組んだ符号化器と、load_model の出力が一致することを見る"},"引数":[],"戻り値":[]}
        model, cfg, _ = trainer.load_model(str(self.student), "cpu")
        self.assertIsInstance(model, distill.SmallEncoder)
        self.assertEqual(cfg["arch"], "small_encoder")
        saved = torch.load(self.student / "model.pt", map_location="cpu", weights_only=True)
        ref = distill.SmallEncoder(trainer.VOCAB + cfg["vocab_merges"], cfg["d_model"], cfg["n_head"], cfg["context"])
        ref.load_state_dict(saved)
        ref.eval()
        with torch.no_grad():
            out = model(PROBE)
            expect = ref(PROBE)
        self.assertEqual(tuple(out.shape), (1, 5, trainer.VOCAB + cfg["vocab_merges"]))
        self.assertTrue(torch.equal(out, expect))
        for k, v in model.state_dict().items():
            self.assertTrue(torch.equal(v, saved[k]), k)  # 保存前と同じ重み

    def test_existing_kinds_still_load(self):
        # {"責務":{"test_existing_kinds_still_load":"既存の種類を保存して読み直し、出力が保存前と一致することを見る（回帰）"},"引数":[],"戻り値":[]}
        for arch in ("transformer", "gru", "lstm", "ssm", "llama", "hybrid"):
            with self.subTest(arch=arch):
                cfg = {"arch": arch, "d_model": 16, "n_layer": 1, "n_head": 2, "context": 16,
                       "vocab_merges": 0}
                torch.manual_seed(0)
                orig = trainer.make_model(cfg).eval()
                out_dir = self.root / f"plain_{arch}"
                save_plain(out_dir, arch, orig)
                model, got, _ = trainer.load_model(str(out_dir), "cpu")
                self.assertEqual(got["arch"], arch)
                self.assertIs(type(model), type(orig))
                with torch.no_grad():
                    self.assertTrue(torch.equal(model(PROBE), orig(PROBE)))

    def test_broken_small_encoder_artifact_is_rejected(self):
        # {"責務":{"test_broken_small_encoder_artifact_is_rejected":"壊れた small_encoder の成果物を InputError で拒否することを見る"},"引数":[],"戻り値":[]}
        cfg_path = self.student / "config.json"
        original_cfg = cfg_path.read_text(encoding="utf-8")

        # 語彙の大きさが合わない設定
        bad = json.loads(original_cfg)
        bad["vocab_size"] = trainer.VOCAB + 5
        cfg_path.write_text(json.dumps(bad), encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            trainer.load_model(str(self.student), "cpu")
        cfg_path.write_text(original_cfg, encoding="utf-8")

        # 重みの形が合わない設定（d_model が違う）
        bad = json.loads(original_cfg)
        bad["d_model"] = 8
        cfg_path.write_text(json.dumps(bad), encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            trainer.load_model(str(self.student), "cpu")
        cfg_path.write_text(original_cfg, encoding="utf-8")

        # 別の種類の重み（transformer）を small_encoder の設定に入れた
        wrong = self.root / "wrong_weights"
        wrong.mkdir()
        (wrong / "config.json").write_text(original_cfg, encoding="utf-8")
        torch.save(trainer.make_model({"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2,
                                       "context": 16, "vocab_merges": 0}).state_dict(), wrong / "model.pt")
        with self.assertRaises(trainer.InputError):
            trainer.load_model(str(wrong), "cpu")

        # 重みのファイルが無い
        missing = self.root / "missing_weights"
        missing.mkdir()
        (missing / "config.json").write_text(original_cfg, encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            trainer.load_model(str(missing), "cpu")


if __name__ == "__main__":
    unittest.main()
