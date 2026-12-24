# wire_agent_config_check の試験（unittest）。正常系と、絶対パス・.. ・NUL・文字列でない値の拒否を確かめる。
# {"責務":{"module":"wire_agent_config_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい相対パスで config の絶対パスが返ることを確かめる","絶対パス・.. ・NUL で ValueError になることを確かめる","rel_path・config_root・params の型の誤りで TypeError になることを確かめる","外へ出るシンボリックリンクを拒否することを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"一時フォルダを作って消す","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import os
import tempfile
import unittest

import wire_agent_config_check as wire
from wire_test_support import make_temp_dir


class TestWireAgentConfigCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は一時フォルダを作り、終わったら消す"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"一時フォルダ"},"エラー":{"AssertionError":"期待と異なる時"}}

    # {"責務":"設定フォルダを一時的に作り、中に runs/night.json を置く","処理":["一時フォルダを作る","runs フォルダと空の設定ファイルを作る"],"引数":{},"戻り値":{"型":"str","内容":"設定フォルダの絶対パス"},"副作用":{"ファイル":"一時フォルダを作る"},"エラー":{"OSError":"作成に失敗した時"}}
    def setUp(self):
        tmp_path, self._cleanup_tmp = make_temp_dir()
        self.root = os.path.realpath(tmp_path)
        os.makedirs(os.path.join(self.root, "runs"))
        with open(os.path.join(self.root, "runs", "night.json"), "w", encoding="utf-8") as f:
            f.write("{}")

    # {"責務":"一時フォルダを消す","処理":["TemporaryDirectory を閉じる"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"一時フォルダを消す"},"エラー":{}}
    def tearDown(self):
        self._cleanup_tmp()

    # 正常系: 相対パスで config の絶対パスが返り、例外が出ない
    def test_ok_path_returns_config_absolute_path(self):
        result = wire.run({"config_root": self.root, "rel_path": "runs/night.json"})
        self.assertIsInstance(result, dict)
        self.assertEqual(result["config"], os.path.join(self.root, "runs", "night.json"))

    # 絶対パスの rel_path は ValueError にする
    def test_absolute_rel_path_is_rejected(self):
        with self.assertRaises(ValueError):
            wire.run({"config_root": self.root, "rel_path": os.path.join(self.root, "runs", "night.json")})

    # .. を含む rel_path は ValueError にする
    def test_dotdot_rel_path_is_rejected(self):
        with self.assertRaises(ValueError):
            wire.run({"config_root": self.root, "rel_path": "runs/../../etc/passwd"})

    # NUL を含む rel_path は ValueError にする
    def test_nul_rel_path_is_rejected(self):
        with self.assertRaises(ValueError):
            wire.run({"config_root": self.root, "rel_path": "runs/night\x00.json"})

    # rel_path が文字列でない時は TypeError にする
    def test_non_str_rel_path_is_rejected(self):
        with self.assertRaises(TypeError):
            wire.run({"config_root": self.root, "rel_path": 5})

    # config_root が文字列でない時は TypeError にする
    def test_non_str_config_root_is_rejected(self):
        with self.assertRaises(TypeError):
            wire.run({"config_root": None, "rel_path": "runs/night.json"})

    # params が dict でない時は TypeError にする
    def test_non_dict_params_is_rejected(self):
        with self.assertRaises(TypeError):
            wire.run(["runs/night.json"])

    # 設定フォルダの外へ出るシンボリックリンクは ValueError にする
    def test_outward_symlink_is_rejected(self):
        outside = tempfile.mkdtemp()
        try:
            link = os.path.join(self.root, "runs", "outside_link")
            os.symlink(outside, link)
            with self.assertRaises(ValueError):
                wire.run({"config_root": self.root, "rel_path": "runs/outside_link/x.json"})
        finally:
            os.rmdir(outside)

    # OP_NAME の値を確かめる
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_config_op")


if __name__ == "__main__":
    unittest.main()
