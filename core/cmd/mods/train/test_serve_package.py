# モデルパッケージの HTTP 配信の試験（U194）。種類ごとの応答、画像の PGM、誤った要求の拒否を、ループバックの実サーバーで確かめる。
# {"責務":{"module":"serve_package の POST /package を、実サーバーに送って応答を確かめる"},
#  "処理":["小さなパッケージを一時フォルダに作り、ループバックで配信する","text・image_describe・image_generate を送り、応答を確かめる","誤った本文・パス・種類を送り、400 と 404 を確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import json
import os
import re
import shutil
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest import mock

import img2txt
import ngram
import package
import serve_package
import txt2img


def _image(v):
    return [[v] * 8 for _ in range(8)]


class ServePackageTest(unittest.TestCase):
    # 実サーバーを一つ立て、各種の要求を送る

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
            json.dump([{"pixels": _image(0), "text": "dark"}, {"pixels": _image(255), "text": "light"}], f)
        img_desc = os.path.join(root, "img_desc")
        img2txt.img2txt_train({"dataset": cap, "out_dir": img_desc, "d_model": 16, "steps": 1, "seed": 0})
        pkg = os.path.join(root, "pkg")
        package.package_build({"out_dir": pkg, "roles": {
            "conversation": conv, "image_gen": img_gen, "image_describe": img_desc}})
        cls.server = serve_package.start_package(pkg, port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def _post(self, body, path="/package"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read())

    def test_text_kind_returns_reply(self):
        # 会話の種類は 200 と、返答の文字列を返す
        status, doc = self._post({"kind": "text", "text": "the team", "max_new_tokens": 8, "seed": 0})
        self.assertEqual(status, 200)
        self.assertEqual(doc["kind"], "text")
        self.assertIsInstance(doc["text"], str)

    def test_image_describe_returns_text(self):
        # 画像説明は画像から説明文を返す
        status, doc = self._post({"kind": "image_describe", "pixels": _image(0), "max_new_tokens": 4})
        self.assertEqual(status, 200)
        self.assertIsInstance(doc["text"], str)

    def test_image_generate_returns_pgm_without_path(self):
        # 画像生成は PGM の文字列を返し、保存先（パス）は返さない
        status, doc = self._post({"kind": "image_generate", "text": "a bright sun", "max_new_tokens": 8, "seed": 0})
        self.assertEqual(status, 200)
        self.assertTrue(doc["pgm"].startswith("P2"))
        self.assertNotIn("out_path", doc)

    # {"責務":{"test_capabilities_lists_image_roles":"kind が capabilities の要求は、画像の機能と値を返す"},"引数":{},"戻り値":"なし"}
    def test_capabilities_lists_image_roles(self):
        status, doc = self._post({"kind": "capabilities"})
        self.assertEqual(status, 200)
        self.assertTrue(doc["image_generate"])
        self.assertTrue(doc["image_describe"])
        self.assertEqual(doc["image_channels"], 1)
        self.assertEqual(doc["image_patch"], img2txt.PATCH)
        self.assertEqual(len(doc["models"]), 1)

    # {"責務":{"test_capabilities_returns_resource_modes":"capabilities は GET /resources と同じ内容を resource_modes に入れて返す（U490）"},"引数":{},"戻り値":"なし"}
    def test_capabilities_returns_resource_modes(self):
        fixed = {"ram_free_bytes": 100, "vram_free_bytes": None, "cores": 4, "alternatives": []}
        with mock.patch("serve_main.resources_doc", return_value=fixed):
            status, doc = self._post({"kind": "capabilities"})
        self.assertEqual(status, 200)
        self.assertEqual(doc["resource_modes"], fixed)
        self.assertIn("image_generate", doc)  # 従来の項目はそのまま

    # {"責務":{"test_capabilities_omits_resource_modes_when_unavailable":"資源が取れない時は resource_modes を省き、他の項目は従来どおり返す（U490）"},"引数":{},"戻り値":"なし"}
    def test_capabilities_omits_resource_modes_when_unavailable(self):
        with mock.patch("serve_main.resources_doc", side_effect=RuntimeError("資源が読めない")):
            status, doc = self._post({"kind": "capabilities"})
        self.assertEqual(status, 200)
        self.assertNotIn("resource_modes", doc)
        self.assertTrue({"image_generate", "image_describe", "image_channels", "image_patch", "models"} <= set(doc))

    # {"責務":{"test_capabilities_resource_modes_has_get_resources_keys":"実際の資源の値は、GET /resources と同じキーを持つ（値の大きさは機ごとなので見ない）"},"引数":{},"戻り値":"なし"}
    def test_capabilities_resource_modes_has_get_resources_keys(self):
        status, doc = self._post({"kind": "capabilities"})
        self.assertEqual(status, 200)
        self.assertEqual(set(doc["resource_modes"]), {"ram_free_bytes", "vram_free_bytes", "cores", "alternatives", "idle_monitor"})

    # {"責務":{"test_chat_defaults_match_resource_modes":"gui/chat/app.js の既定の資源の設定が、resource_modes.DEFAULTS と同じ（U488）"},"引数":{},"戻り値":"なし"}
    def test_chat_defaults_match_resource_modes(self):
        import resource_modes
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..")
        with open(os.path.join(root, "gui", "chat", "app.js"), encoding="utf-8") as f:
            src = f.read()
        m = re.search(r"var RESOURCE_DEFAULTS = (\{[^;]*\});", src)
        self.assertIsNotNone(m, "RESOURCE_DEFAULTS が gui/chat/app.js にありません")
        self.assertEqual(json.loads(m.group(1)), resource_modes.DEFAULTS)

    # {"責務":{"test_capabilities_hides_missing_roles":"画像の役割が無いパッケージは、画像の機能を false で返す"},"引数":{},"戻り値":"なし"}
    def test_capabilities_hides_missing_roles(self):
        doc = serve_package.capabilities(os.path.join(self.tmp.name, "conv_only"))
        self.assertFalse(doc["image_generate"])
        self.assertFalse(doc["image_describe"])

    # {"責務":{"test_capabilities_returns_trained_image_size":"img2txt が書いた image_size（学習の画像の一辺。U476）を capabilities が返す"},"引数":{},"戻り値":"なし"}
    def test_capabilities_returns_trained_image_size(self):
        status, doc = self._post({"kind": "capabilities"})
        self.assertEqual(status, 200)
        self.assertEqual(doc["image_size"], len(_image(0)))

    # {"責務":{"test_capabilities_omits_image_size_without_value":"成果物に image_size が無い（従来の成果物）時は、capabilities に image_size を出さない"},"引数":{},"戻り値":"なし"}
    def test_capabilities_omits_image_size_without_value(self):
        src = os.path.join(self.tmp.name, "img_desc")
        dst = os.path.join(self.tmp.name, "img_desc_legacy")
        shutil.copytree(src, dst)
        cfg_path = os.path.join(dst, "config.json")
        with open(cfg_path, encoding="utf-8") as f:
            cfg = json.load(f)
        cfg.pop("image_size", None)
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f)
        pkg = os.path.join(self.tmp.name, "pkg_legacy")
        package.package_build({"out_dir": pkg, "roles": {
            "conversation": os.path.join(self.tmp.name, "conv"),
            "image_gen": os.path.join(self.tmp.name, "img_gen"),
            "image_describe": dst}})
        doc = serve_package.capabilities(pkg)
        self.assertTrue(doc["image_describe"])
        self.assertNotIn("image_size", doc)

    # {"責務":{"test_capabilities_returns_artifact_image_size":"画像説明の成果物の config.json に image_size があれば、capabilities はその値を返す"},"引数":{},"戻り値":"なし"}
    def test_capabilities_returns_artifact_image_size(self):
        src = os.path.join(self.tmp.name, "img_desc")
        dst = os.path.join(self.tmp.name, "img_desc_sized")
        shutil.copytree(src, dst)
        with open(os.path.join(dst, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        cfg["image_size"] = 16
        with open(os.path.join(dst, "config.json"), "w", encoding="utf-8") as f:
            json.dump(cfg, f)
        pkg = os.path.join(self.tmp.name, "pkg_sized")
        package.package_build({"out_dir": pkg, "roles": {
            "conversation": os.path.join(self.tmp.name, "conv"),
            "image_gen": os.path.join(self.tmp.name, "img_gen"),
            "image_describe": dst}})
        doc = serve_package.capabilities(pkg)
        self.assertEqual(doc["image_size"], 16)
        self.assertTrue(doc["image_describe"])

    # {"責務":{"test_image_size_accepts_only_valid_values":"image_size は整数で 0 より大きく、patch の倍数で上限以下の時だけ使う"},"引数":{},"戻り値":"なし"}
    def test_image_size_accepts_only_valid_values(self):
        patch = img2txt.PATCH
        self.assertEqual(serve_package._image_size({"image_size": 16}, patch), 16)
        self.assertEqual(serve_package._image_size({"image_size": 256}, patch), 256)
        for bad in [None, True, "16", 16.0, 0, -4, 6, 512]:
            self.assertIsNone(serve_package._image_size({"image_size": bad}, patch), bad)
        self.assertIsNone(serve_package._image_size({}, patch))

    def test_unknown_field_is_refused(self):
        # 許されていない項目（保存先の指定など）は 400 で拒否する
        status, doc = self._post({"kind": "text", "text": "x", "out_path": "/tmp/evil.pgm"})
        self.assertEqual(status, 400)
        self.assertIn("error", doc)

    def test_bad_kind_and_bad_json_are_refused(self):
        # 未知の種類と、JSON でない本文は 400 で拒否する
        self.assertEqual(self._post({"kind": "video", "text": "x"})[0], 400)
        self.assertEqual(self._post(b"{not json")[0], 400)

    def test_wrong_path_is_not_found(self):
        # POST /package 以外の path は 404
        self.assertEqual(self._post({"kind": "text", "text": "x"}, path="/other")[0], 404)

    # {"責務":{"test_single_package_accepts_its_name":"成果物が一つの時も、model にその名前を書けば通り、未知の名前は 400 になる"},"引数":{},"戻り値":"なし"}
    def test_single_package_accepts_its_name_and_refuses_unknown(self):
        ok = self._post({"kind": "text", "text": "the team", "model": "pkg", "max_new_tokens": 4, "seed": 0})
        self.assertEqual(ok[0], 200)
        self.assertEqual(ok[1]["kind"], "text")
        self.assertEqual(self._post({"kind": "text", "text": "x", "model": "nope"})[0], 400)


# {"責務":{"_send":"ループバックの配信へ、本文を POST して（状態, JSON）を返す"},"引数":{"port":"ポート","body":"本文（辞書かバイト列）","path":"パス"},"戻り値":"(状態, 辞書)"}
def _send(port, body, path="/package"):
    data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


class ServePackageModelsTest(unittest.TestCase):
    # 成果物を二つ配信し、要求の model で選べること・一覧・未知の名前の拒否を、実サーバーで確かめる

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.tmp.name
        corpus = os.path.join(root, "corpus.txt")
        with open(corpus, "w", encoding="utf-8") as f:
            f.write("the team scored a goal\nthe player won the match\nadd salt to the hot pan\n")
        conv = os.path.join(root, "conv")
        ngram.ngram_train({"dataset": corpus, "out_dir": conv, "order": 3, "k": 0.1})
        cls.folders = []
        for name in ["alpha", "beta"]:
            folder = os.path.join(root, name)
            package.package_build({"out_dir": folder, "roles": {"conversation": conv}})
            cls.folders.append(folder)
        cls.server = serve_package.start_package(cls.folders, port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    # {"責務":{"test_capabilities_lists_all_models":"capabilities の models は、読み込んだ成果物の名前を一覧の順に返す"},"引数":{},"戻り値":"なし"}
    def test_capabilities_lists_all_models(self):
        status, doc = _send(self.port, {"kind": "capabilities"})
        self.assertEqual(status, 200)
        self.assertEqual(doc["models"], [{"id": "alpha"}, {"id": "beta"}])

    # {"責務":{"test_model_selects_the_package":"model に名前を書くと、その成果物で返答する"},"引数":{},"戻り値":"なし"}
    def test_model_selects_the_package(self):
        for name in ["alpha", "beta"]:
            status, doc = _send(self.port, {"kind": "text", "text": "the team", "model": name,
                                            "max_new_tokens": 4, "seed": 0})
            self.assertEqual(status, 200, name)
            self.assertEqual(doc["kind"], "text")

    # {"責務":{"test_no_model_uses_first_package":"model が無い時は一覧の先頭の成果物で返答する（単一の時と同じ動き）"},"引数":{},"戻り値":"なし"}
    def test_no_model_uses_first_package(self):
        status, doc = _send(self.port, {"kind": "text", "text": "the team", "max_new_tokens": 4, "seed": 0})
        self.assertEqual(status, 200)
        self.assertEqual(doc["kind"], "text")

    # {"責務":{"test_unknown_or_non_string_model_is_400":"未知の名前と文字列でない model は 400 になる（capabilities も同じ）"},"引数":{},"戻り値":"なし"}
    def test_unknown_or_non_string_model_is_400(self):
        self.assertEqual(_send(self.port, {"kind": "text", "text": "x", "model": "gamma"})[0], 400)
        self.assertEqual(_send(self.port, {"kind": "text", "text": "x", "model": 3})[0], 400)
        self.assertEqual(_send(self.port, {"kind": "text", "text": "x", "model": None})[0], 400)
        self.assertEqual(_send(self.port, {"kind": "capabilities", "model": "gamma"})[0], 400)

    # {"責務":{"test_default_pick_is_first":"_pick は model が無い時に一覧の先頭を選ぶ"},"引数":{},"戻り値":"なし"}
    def test_default_pick_is_first(self):
        packs = serve_package._packages(self.folders)
        self.assertEqual(serve_package._pick(packs, {}), self.folders[0])

    # {"責務":{"test_duplicate_or_empty_list_is_refused":"同じ名前の成果物と空の一覧は ValueError になる"},"引数":{},"戻り値":"なし"}
    def test_duplicate_or_empty_list_is_refused(self):
        dup = os.path.join(self.tmp.name, "other", "alpha")
        with self.assertRaises(ValueError):
            serve_package._packages([self.folders[0], dup])
        with self.assertRaises(ValueError):
            serve_package._packages([])


if __name__ == "__main__":
    unittest.main()
