# wire_user_preset_check の run を検査する unittest（N310）。一時ディレクトリだけを使い、通信はしない。
# {"責務":{"module":"save・load・list の正常系、不正な action・name（../ を含む）・config・params の拒否、存在しない Preset の拒否を確かめる"},
#  "処理":["各テストで一時ディレクトリを作り、終わったら消す","save の結果と保存ファイルを確かめる","load で保存内容が戻ることを確かめる","list で名前の昇順の一覧を確かめる","不正な入力で ValueError・TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"テストの結果を unittest が報告する"},
#  "副作用":{"ファイル":"一時ディレクトリを作って消すだけ","通信":"なし"},
#  "エラー":{"AssertionError":"期待と異なる結果の時"}}
import os
import shutil
import tempfile
import unittest

import wire_user_preset_check as wire
from wire_user_preset_check import OP_NAME, run


# {"責務":"run の入出力の規格を、一時ディレクトリを使って確かめる","処理":["setUp で一時ディレクトリを作る","tearDown で一時ディレクトリを消す"],"引数":{"なし":"unittest.TestCase の規格に従う"},"戻り値":{"型":"なし","内容":"各テストメソッドを実行する"},"副作用":{"ファイル":"一時ディレクトリの作成と削除","通信":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class TestWireUserPresetCheck(unittest.TestCase):
    # 試験ごとに空の一時ディレクトリを用意する
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        # 保存先の固定の場所を一時フォルダに差し替え、呼び出し側は名前だけを渡す
        self._old_root = wire._PRESET_ROOT
        wire._PRESET_ROOT = self.tmp
        self.store = "presets"

    # 試験の後始末として一時ディレクトリを消す
    def tearDown(self):
        wire._PRESET_ROOT = self._old_root
        shutil.rmtree(self.tmp, ignore_errors=True)

    # 操作の名前が規格どおりであることを確かめる
    def test_op_name_is_fixed(self):
        self.assertEqual(OP_NAME, "utility_user_preset_op")

    # save で保存先のパスが返り、ファイルができることを確かめる
    def test_save_returns_path_and_writes_file(self):
        result = run({"action": "save", "name": "mine", "config": {"layers": 4}, "store_dir": self.store})
        self.assertTrue(result["ok"])
        self.assertEqual(result["action"], "save")
        self.assertTrue(os.path.isfile(result["path"]))

    # load で保存した設定（日本語を含む）が同じ内容で戻ることを確かめる
    def test_load_returns_saved_config(self):
        cfg = {"layers": 4, "note": "やさしい日本語"}
        run({"action": "save", "name": "mine", "config": cfg, "store_dir": self.store})
        result = run({"action": "load", "name": "mine", "store_dir": self.store})
        self.assertEqual(result["config"], cfg)
        self.assertEqual(result["name"], "mine")

    # list が保存済みの名前を昇順で返すことを確かめる（保存先が無い時は空）
    def test_list_returns_sorted_names(self):
        self.assertEqual(run({"action": "list", "store_dir": self.store})["names"], [])
        for bad in ("../x", "a/b", "/etc"):
            with self.assertRaises(ValueError):
                run({"action": "list", "store_dir": bad})
        run({"action": "save", "name": "b-one", "config": {}, "store_dir": self.store})
        run({"action": "save", "name": "a_two", "config": {}, "store_dir": self.store})
        result = run({"action": "list", "store_dir": self.store})
        self.assertEqual(result["names"], ["a_two", "b-one"])

    # 存在しない Preset を読むと、学習画面に出せる ValueError になることを確かめる
    def test_load_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"action": "load", "name": "none", "store_dir": self.store})

    # 未知の action は ValueError になることを確かめる
    def test_bad_action_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"action": "delete", "store_dir": self.store})

    # ../ を含む名前は保存も読込も ValueError になり、ファイルが外に出ないことを確かめる
    def test_bad_name_with_parent_path_is_rejected(self):
        with self.assertRaises(ValueError):
            run({"action": "save", "name": "../escape", "config": {}, "store_dir": self.store})
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "escape.json")))
        with self.assertRaises(ValueError):
            run({"action": "load", "name": "../escape", "store_dir": self.store})

    # config が dict でない時は ValueError になることを確かめる
    def test_save_non_dict_config_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"action": "save", "name": "mine", "config": [1, 2], "store_dir": self.store})

    # params が dict でない時は TypeError になることを確かめる
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["save"])

    # store_dir が無い、または空の時は ValueError になることを確かめる
    def test_missing_store_dir_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"action": "list"})
        with self.assertRaises(ValueError):
            run({"action": "list", "store_dir": ""})


if __name__ == "__main__":
    unittest.main()
