# gru のパッケージを段階応答（package_stream）で生成する経路の試験（Z125）。
# 小さな設定（CPU・d_model 16・1 層・5 歩）で gru の会話モデルを学習し、段階応答の断片が届くことと、
# 最後まで読み切って（done で終わって）断片の連結が空でないことを確かめる。
# 標準ライブラリ unittest と torch のみ。ネットワークは使わず、一時フォルダだけを使う。
import tempfile
import unittest
from pathlib import Path

import package
import trainer

# 小さな設定。試験が速く終わるよう、学習の既定を差し替える
SMALL_CFG = {
    "arch": "gru",
    "d_model": 16,
    "n_layer": 1,
    "steps": 5,
    "context": 16,
    "batch_size": 4,
    "lr": 0.01,
    "seed": 0,
    "device": "cpu",
    "method": "adamw",
}


# {"責務":{"GruStreamGenerateTest":"gru の会話モデルを段階応答で生成し、断片が届き連結が空でないことを確かめる"},"処理":["一時フォルダで gru の会話モデルを 5 歩だけ学習する","パッケージを組み立てる","package_stream を最後まで読み、断片と連結を確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}
class GruStreamGenerateTest(unittest.TestCase):

    # {"責務":{"setUpClass":"小さな gru の会話モデルを一時フォルダに学習し、パッケージを一度だけ作る"},"処理":["一時フォルダに学習用のテキストを書く","SMALL_CFG で gru を 5 歩学習する","学習の成果物を会話モデルとしてパッケージにまとめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        corpus = root / "corpus.txt"
        corpus.write_text("the team scored a goal\nthe player won the match\nadd salt to the hot pan\n" * 30,
                          encoding="utf-8")
        model_dir = root / "conv_gru"
        trainer.train(dict(SMALL_CFG, dataset=str(corpus), out_dir=str(model_dir)))
        cls.pkg = root / "pkg_gru"
        package.package_build({"out_dir": str(cls.pkg), "roles": {"conversation": str(model_dir)}})

    # {"責務":{"tearDownClass":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダを削除"}}
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    # {"責務":{"test_gru_stream_yields_nonempty_pieces_and_ends_done":"gru の段階応答が断片を返し、最後まで読み切れて、連結が空でないことを確かめる"},"処理":["package_stream を 12 歩の生成で呼ぶ","断片を一つずつ集め、少なくとも一つ届くことを確かめる","断片の型が文字列で、空の断片が無いことを確かめる","連結が空でないことを確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"なし"},"エラー":"段階応答が届かない・連結が空の時は AssertionError"}
    def test_gru_stream_yields_nonempty_pieces_and_ends_done(self):
        # gru の段階応答は、断片を順に返し、最後まで読み切って（done で終わって）連結が空でない
        req = {"package_dir": str(self.pkg), "kind": "text", "text": "the team",
               "max_new_tokens": 12, "temperature": 0, "seed": 0}
        pieces = []
        for piece in package.package_stream(req):
            pieces.append(piece)
        self.assertGreater(len(pieces), 0, msg="段階応答の断片が一つも届かない")
        for piece in pieces:
            self.assertIsInstance(piece, str)
            self.assertNotEqual(piece, "", msg="空の断片が届いた")
        joined = "".join(pieces)
        self.assertNotEqual(joined.strip(), "", msg="段階応答の連結が空")


if __name__ == "__main__":
    unittest.main()
