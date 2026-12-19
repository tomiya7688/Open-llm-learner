# モデルパッケージの試験（U193）。役割の組み立て、種類ごとの実行、誤りの拒否を、小さな成果物で確かめる。
# {"責務":{"module":"package の build と run を、会話・画像生成・画像説明の成果物で確かめる"},
#  "処理":["3 種類の成果物を一時フォルダに学習する","build で package.json を書き、誤った役割を拒否することを確かめる","run で各種類の結果と、画像ファイルの書き出しを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import json
import os
import tempfile
import unittest

import img2txt
import ngram
import package
import txt2img

ROWS_TEXT = "the team scored a goal\nthe player won the match\nadd salt to the hot pan\n"


def _image(v):
    return [[v] * 8 for _ in range(8)]


class PackageTest(unittest.TestCase):
    # 三つの成果物を作り、組み立て・実行・拒否を一度に確かめる

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.tmp.name
        cls.text_src = os.path.join(root, "corpus.txt")
        with open(cls.text_src, "w", encoding="utf-8") as f:
            f.write(ROWS_TEXT)
        cls.conv = os.path.join(root, "conv")
        ngram.ngram_train({"dataset": cls.text_src, "out_dir": cls.conv, "order": 3, "k": 0.1})
        cls.img_gen_data = os.path.join(root, "t2i.json")
        with open(cls.img_gen_data, "w", encoding="utf-8") as f:
            json.dump([{"text": "sun", "pixels": [[250, 250], [250, 250]]},
                        {"text": "night", "pixels": [[5, 5], [5, 5]]}] * 4, f)
        cls.img_gen = os.path.join(root, "img_gen")
        txt2img.txt2img_train({"dataset": cls.img_gen_data, "out_dir": cls.img_gen, "steps": 20, "d_model": 16,
                               "n_layer": 1, "n_head": 2})
        cls.img_data = os.path.join(root, "caption.json")
        with open(cls.img_data, "w", encoding="utf-8") as f:
            json.dump([{"pixels": _image(0), "text": "dark"}, {"pixels": _image(255), "text": "light"}], f)
        cls.img_desc = os.path.join(root, "img_desc")
        img2txt.img2txt_train({"dataset": cls.img_data, "out_dir": cls.img_desc, "d_model": 16, "steps": 1,
                               "seed": 0})
        cls.pkg = os.path.join(root, "pkg")
        cls.build = package.package_build({"out_dir": cls.pkg, "roles": {
            "conversation": cls.conv, "image_gen": cls.img_gen, "image_describe": cls.img_desc}})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_build_writes_relative_roles(self):
        # package.json が形式と役割を持ち、パスは相対で書かれる
        with open(os.path.join(self.pkg, "package.json"), encoding="utf-8") as f:
            doc = json.load(f)
        self.assertEqual(doc["format"], package.FORMAT)
        self.assertEqual(set(doc["roles"]), {"conversation", "image_gen", "image_describe"})
        for rel in doc["roles"].values():
            self.assertFalse(os.path.isabs(rel))
        self.assertEqual(self.build["roles"], ["conversation", "image_describe", "image_gen"])

    def test_build_refuses_wrong_role_kind(self):
        # 画像生成の成果物を会話の役割に入れると拒否する
        with self.assertRaises(ValueError):
            package.package_build({"out_dir": os.path.join(self.tmp.name, "x"),
                                   "roles": {"conversation": self.img_gen}})

    def test_build_refuses_image_gen_without_conversation(self):
        # 指示文を書く会話モデルが無い画像生成は拒否する
        with self.assertRaises(ValueError):
            package.package_build({"out_dir": os.path.join(self.tmp.name, "y"),
                                   "roles": {"image_gen": self.img_gen}})

    def test_text_run_returns_reply(self):
        # 会話の種類は、会話モデルの続きを文字列で返す
        res = package.package_run({"package_dir": self.pkg, "kind": "text", "text": "the team",
                                   "max_new_tokens": 8, "seed": 0})
        self.assertEqual(res["kind"], "text")
        self.assertIsInstance(res["text"], str)

    def test_image_generate_writes_pgm(self):
        # 画像生成は指示文を書いてから画像を保存し、保存先と大きさを返す
        out = os.path.join(self.tmp.name, "out.pgm")
        res = package.package_run({"package_dir": self.pkg, "kind": "image_generate", "text": "a bright sun",
                                   "out_path": out, "max_new_tokens": 8, "seed": 0})
        self.assertTrue(os.path.exists(out))
        self.assertTrue(res["prompt"])
        self.assertEqual(res["out_path"], out)
        with open(out, encoding="ascii") as f:
            self.assertEqual(f.readline().strip(), "P2")

    def test_image_describe_returns_text(self):
        # 画像説明は画像から文字列を返す
        res = package.package_run({"package_dir": self.pkg, "kind": "image_describe", "pixels": _image(0),
                                   "max_new_tokens": 4})
        self.assertEqual(res["kind"], "image_describe")
        self.assertIsInstance(res["text"], str)

    def test_run_refuses_bad_input(self):
        # 未知の種類・無い役割・誤った入力は拒否する
        cases = [
            {"package_dir": self.pkg, "kind": "video", "text": "x"},
            {"package_dir": self.pkg, "kind": "text", "text": ""},
            {"package_dir": self.pkg, "kind": "text", "text": "x", "max_new_tokens": 0},
        ]
        for req in cases:
            with self.subTest(req=req), self.assertRaises(ValueError):
                package.package_run(req)

    def test_describe_lists_available_kinds(self):
        # 記述は役割と、三つの種類が使えるかを返す（揃ったパッケージでは全部使える）
        res = package.package_describe({"package_dir": self.pkg})
        self.assertEqual(res["roles"], ["conversation", "image_describe", "image_gen"])
        self.assertTrue(all(k["available"] for k in res["kinds"].values()))

    def test_describe_reports_instruction_presence(self):
        # 会話の指示は要求ごとに渡すので、無し・空白だけ・ある場合を system_prompt の真偽で返す
        base = {"package_dir": self.pkg}
        self.assertFalse(package.package_describe(base)["system_prompt"])
        self.assertFalse(package.package_describe({**base, "system_prompt": "  \n "})["system_prompt"])
        self.assertTrue(package.package_describe({**base, "system_prompt": "簡潔に答えてください"})["system_prompt"])
        with self.assertRaises(ValueError):
            package.package_describe({**base, "system_prompt": 3})

    def test_describe_marks_missing_roles(self):
        # 画像説明の役割が無いパッケージでは、その種類は使えないと書く
        only = os.path.join(self.tmp.name, "only_conv_desc")
        package.package_build({"out_dir": only, "roles": {"conversation": self.conv}})
        res = package.package_describe({"package_dir": only})
        self.assertFalse(res["kinds"]["image_describe"]["available"])
        self.assertTrue(res["kinds"]["text"]["available"])

    def test_run_refuses_missing_role(self):
        # 画像説明の役割が無いパッケージに画像説明を頼むと拒否する
        only = os.path.join(self.tmp.name, "only_conv")
        package.package_build({"out_dir": only, "roles": {"conversation": self.conv}})
        with self.assertRaises(ValueError):
            package.package_run({"package_dir": only, "kind": "image_describe", "pixels": _image(0)})


if __name__ == "__main__":
    unittest.main()
