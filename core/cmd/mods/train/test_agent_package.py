# エージェントのパッケージ道具の試験（U196）。会話と画像生成の道具が、パッケージと画像フォルダの中だけで動くことを確かめる。
# {"責務":{"module":"agent の make_package_tools と call_tool を通して、会話と画像生成の道具の範囲と結果を確かめる"},
#  "処理":["会話・画像生成の成果物を一時フォルダに作り、パッケージにまとめる","画像生成の道具が連番の PGM を画像フォルダに書くことを確かめる","画像フォルダが無い時と、保存先の指定を拒否・無視することを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import json
import os
import tempfile
import unittest

import agent
import img2txt
import ngram
import package
import txt2img


class AgentPackageTest(unittest.TestCase):
    # 一つのパッケージを作り、道具の動きを確かめる

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.tmp.name
        corpus = os.path.join(root, "corpus.txt")
        with open(corpus, "w", encoding="utf-8") as f:
            f.write("the team scored a goal\nthe player won the match\nadd salt to the hot pan\n")
        conv = os.path.join(root, "conv")
        ngram.ngram_train({"dataset": corpus, "out_dir": conv, "order": 3, "k": 0.1})
        t2i = os.path.join(root, "t2i.json")
        with open(t2i, "w", encoding="utf-8") as f:
            json.dump([{"text": "sun", "pixels": [[250, 250], [250, 250]]},
                       {"text": "night", "pixels": [[5, 5], [5, 5]]}] * 4, f)
        img_gen = os.path.join(root, "img_gen")
        txt2img.txt2img_train({"dataset": t2i, "out_dir": img_gen, "steps": 20, "d_model": 16,
                               "n_layer": 1, "n_head": 2})
        cap = os.path.join(root, "cap.json")
        with open(cap, "w", encoding="utf-8") as f:
            json.dump([{"pixels": [[0] * 8] * 8, "text": "dark"}], f)
        img_desc = os.path.join(root, "img_desc")
        img2txt.img2txt_train({"dataset": cap, "out_dir": img_desc, "d_model": 16, "steps": 1, "seed": 0})
        cls.pkg = os.path.join(root, "pkg")
        package.package_build({"out_dir": cls.pkg, "roles": {
            "conversation": conv, "image_gen": img_gen, "image_describe": img_desc}})
        cls.images = os.path.join(root, "images")
        os.makedirs(cls.images)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_without_image_folder_only_text_tool(self):
        # 画像フォルダを指定しない時は、画像生成の道具を作らない
        tools = agent.make_package_tools(self.pkg)
        self.assertEqual(set(tools), {"package_text"})

    def test_text_tool_returns_string(self):
        # 会話の道具は、返答の文字列を返す
        tools = agent.make_package_tools(self.pkg)
        out = agent.call_tool(json.dumps({"tool": "package_text", "args": {"text": "the team"}}), tools)
        self.assertTrue(out["ok"])

    def test_image_tool_writes_numbered_pgm_in_folder(self):
        # 画像の道具は、画像フォルダの中に連番の PGM を書き、保存先を指定させない
        tools = agent.make_package_tools(self.pkg, self.images)
        evil = os.path.join(self.tmp.name, "evil.pgm")
        out = agent.call_tool(json.dumps({"tool": "package_image",
                                          "args": {"text": "a bright sun", "out_path": evil}}), tools)
        self.assertTrue(out["ok"])
        self.assertTrue(os.path.exists(os.path.join(self.images, "image_1.pgm")))
        self.assertFalse(os.path.exists(evil))
        self.assertEqual(json.loads(out["observation"])["out_path"], os.path.join(self.images, "image_1.pgm"))

    def test_missing_image_folder_is_refused(self):
        # 存在しない画像フォルダは作成の時点で拒否する
        with self.assertRaises(ValueError):
            agent.make_package_tools(self.pkg, os.path.join(self.tmp.name, "nope"))

    def test_bad_package_is_refused(self):
        # パッケージでないフォルダは拒否する
        with self.assertRaises(ValueError):
            agent.make_package_tools(self.tmp.name)


if __name__ == "__main__":
    unittest.main()
