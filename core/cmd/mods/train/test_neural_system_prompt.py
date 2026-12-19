#!/usr/bin/env python3
# 神経モデル（trainer.generate）の経路で、会話の指示（system_prompt）が利用者の文の前に入った要求になることを確かめる試験。
# 小さな設定（d_model 16・1 層・5 歩）の gru を実際に学習し、package_run の text 応答で trainer.generate へ渡る要求の文字列を見る。CPU で数秒、ネットワークには接続しない。
# {"責務":{"NeuralSystemPromptTest":"会話の指示が神経モデルの応答の要求の先頭に入り、指示が無い時は従来どおり利用者の文だけになることを確かめる"}, "処理":["一時フォルダに小さな学習用テキストを置く","train-all と同じ手順で --arch gru の学習とパッケージ化を行う","trainer.generate を見張りに差し替えて、package_run で指示を入れた要求を送る","見張りが受け取った要求が「指示・改行・利用者の文」の順になっていることを確かめる"], "引数":[], "戻り値":[], "副作用":{"ファイル":"一時フォルダのみ（終了時に削除）"}}
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli_pipeline  # noqa: E402
import package  # noqa: E402
import trainer  # noqa: E402

# 試験を速くするための小さな学習設定（gru の形だけを確かめ、品質は問わない）
SMALL_TRAIN_CONFIG = {
    "arch": "gru", "d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4,
    "steps": 5, "log_every": 5, "eval_every": 5, "device": "cpu",
}
# 試験で使う会話の指示と利用者の文
INSTRUCTION = "必ず一文で答えてください。"
USER_TEXT = "the quick"


def _train_small_gru(dataset, out_dir, package_dir):
    # {"責務":{"_train_small_gru":"train-all と同じ --arch gru の学習とパッケージ化を、小さな設定で実行する"}, "処理":["train-all の引数を作って解析する","cli_pipeline.build_spec で手順を作り、学習の段階だけ小さな設定で上書きする","trainer.pipeline_run_op で学習とパッケージ化を行う"], "引数":{"dataset":"学習用テキストのパス","out_dir":"学習の出力先","package_dir":"パッケージの出力先"}, "戻り値":{"res":"pipeline_run_op の結果の辞書"}, "副作用":{"ファイル":"出力先とパッケージ先に書く"}}
    argv = ["--dataset", str(dataset), "--out-dir", str(out_dir),
            "--package-dir", str(package_dir), "--arch", "gru"]
    spec = cli_pipeline.build_spec(cli_pipeline.build_parser().parse_args(argv))
    spec["steps"][0]["args"].update(SMALL_TRAIN_CONFIG)  # 学習の段階（train）だけ小さくする
    with contextlib.redirect_stdout(io.StringIO()):  # 学習の進み（EVENT 行）は試験の出力に出さない
        return trainer.pipeline_run_op({"spec": spec})


class NeuralSystemPromptTest(unittest.TestCase):
    # {"責務":{"NeuralSystemPromptTest":"神経モデルの応答の要求に会話の指示が前置きされることを、学習済みの gru で確かめる"}, "処理":["setUp で一時フォルダと学習用テキストを用意する","test_ で指示あり・指示なし・空白だけの指示の三つを確かめる"], "引数":[], "戻り値":[], "副作用":{"ファイル":"一時フォルダ"}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"gru を一度だけ小さく学習し、試験の全件で同じパッケージを使う"}, "処理":["一時フォルダを作る","学習用テキストを書く","_train_small_gru で学習とパッケージ化を行い、成功を確かめる"], "引数":[], "戻り値":"なし", "副作用":{"ファイル":"一時フォルダ（tearDownClass で削除）"}}
        cls._tmp = tempfile.TemporaryDirectory()
        root = Path(cls._tmp.name)
        cls.package_dir = root / "pkg"
        dataset = root / "corpus.txt"
        dataset.write_text("the quick brown fox. " * 10, encoding="utf-8")
        res = _train_small_gru(dataset, root / "model", cls.package_dir)
        assert res.get("ok"), res

    @classmethod
    def tearDownClass(cls):
        # {"責務":{"tearDownClass":"一時フォルダを片付ける"}, "処理":["一時フォルダを消す"], "引数":[], "戻り値":"なし", "副作用":{"ファイル":"一時フォルダを削除"}}
        cls._tmp.cleanup()

    def _run_text(self, system_prompt):
        # {"責務":{"_run_text":"trainer.generate を見張りに差し替えて text の応答を作り、見張りが受け取った要求と応答を返す"}, "処理":["trainer.generate を wraps 付きの見張りに差し替える","package_run に text と system_prompt（指定時のみ）を渡す","見張りの最初の呼び出しの prompt を取り出す"], "引数":{"system_prompt":"会話の指示（None なら渡さない）"}, "戻り値":{"reply":"package_run の結果の辞書","prompt":"trainer.generate に渡された要求の文字列"}, "副作用":{}}
        req = {"package_dir": str(self.package_dir), "kind": "text", "text": USER_TEXT, "max_new_tokens": 8}
        if system_prompt is not None:
            req["system_prompt"] = system_prompt
        with mock.patch.object(trainer, "generate", wraps=trainer.generate) as spy:
            reply = package.package_run(req)
        self.assertEqual(spy.call_count, 1, "神経モデルの生成が一度呼ばれていません")
        return reply, spy.call_args.args[0]["prompt"]

    def test_instruction_comes_before_user_text(self):
        # {"責務":{"test_instruction_comes_before_user_text":"指示を入れた要求で、神経モデルへ渡る要求が「指示・改行・利用者の文」の順になり、応答が空でないことを確かめる"}, "処理":["指示を入れて _run_text を呼ぶ","要求が指示・改行・利用者の文になることを見る","応答の種類と文字列が空でないことを見る"], "引数":[], "戻り値":"なし", "副作用":{}}
        reply, prompt = self._run_text(INSTRUCTION)
        self.assertEqual(prompt, INSTRUCTION + "\n" + USER_TEXT)
        self.assertEqual(reply["kind"], "text")
        self.assertIsInstance(reply["text"], str)
        self.assertGreater(len(reply["text"]), 0, "応答の文字列が空です")

    def test_no_instruction_keeps_user_text_only(self):
        # {"責務":{"test_no_instruction_keeps_user_text_only":"指示が無い（None）時は、従来どおり利用者の文だけを要求にすることを確かめる"}, "処理":["指示なしで _run_text を呼ぶ","要求が利用者の文と同じかを見る"], "引数":[], "戻り値":"なし", "副作用":{}}
        _, prompt = self._run_text(None)
        self.assertEqual(prompt, USER_TEXT)

    def test_blank_instruction_is_not_inserted(self):
        # {"責務":{"test_blank_instruction_is_not_inserted":"空白だけの指示は置かず、利用者の文だけを要求にすることを確かめる"}, "処理":["空白だけの指示で _run_text を呼ぶ","要求が利用者の文と同じかを見る"], "引数":[], "戻り値":"なし", "副作用":{}}
        _, prompt = self._run_text("   \n ")
        self.assertEqual(prompt, USER_TEXT)


if __name__ == "__main__":
    unittest.main()
