#!/usr/bin/env python3
# 利用者ごとの保存先の切り替え（U2102）の試験: 追加・重複の拒否・存在しないフォルダの拒否・一覧・取り出し・壊れたファイル・名前の長さの境界。
# {"責務":{"モジュール":"local_profiles.py の add・list_all・root_of が設計書 U2102 の仕様どおりに動くことを確かめる"},
#  "処理":["追加・一覧・取り出しの結果を確かめる","重複・存在しないフォルダ・不正な名前を ValueError にすることを確かめる","壊れた保存ファイルを ValueError にし、書き換えないことを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"テストフォルダの中に一時フォルダを作り、終了時に消す（/tmp は使わない）"}}
import json
import os
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent

import local_profiles  # noqa: E402


class LocalProfilesTest(unittest.TestCase):
    # {"責務":{"LocalProfilesTest":"利用者ごとの保存先の登録と取り出しの試験"},"処理":["一時フォルダの中の保存ファイルと保存先のフォルダで各関数を呼ぶ"],"引数":{},"戻り値":{},"副作用":{}}

    def setUp(self):
        # {"責務":{"setUp":"試験ごとに、テストフォルダの中に一時フォルダ・保存ファイル・保存先のフォルダを用意する"},"処理":["TemporaryDirectory を作る（テストフォルダの中）","保存ファイルのパスと保存先のフォルダを作る"],"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"一時フォルダと保存先のフォルダを作る"}}
        self._tmp = tempfile.TemporaryDirectory(dir=str(HERE))
        self.store = os.path.join(self._tmp.name, "profiles.json")
        self.root_a = os.path.join(self._tmp.name, "a")
        self.root_b = os.path.join(self._tmp.name, "b")
        os.mkdir(self.root_a)
        os.mkdir(self.root_b)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["TemporaryDirectory を閉じて中身を消す"],"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_add_list_and_root_of(self):
        # {"責務":{"test_add_list_and_root_of":"登録した名前の一覧と保存先の取り出しが合うことを確かめる"},"処理":["二件登録する","list_all の順と root_of の値を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        local_profiles.add(self.store, "太郎", self.root_a)
        local_profiles.add(self.store, "hanako2", self.root_b)
        self.assertEqual(
            local_profiles.list_all(self.store),
            [
                {"name": "太郎", "root": os.path.abspath(self.root_a)},
                {"name": "hanako2", "root": os.path.abspath(self.root_b)},
            ],
        )
        self.assertEqual(local_profiles.root_of(self.store, "太郎"), os.path.abspath(self.root_a))
        self.assertEqual(local_profiles.root_of(self.store, "hanako2"), os.path.abspath(self.root_b))

    def test_add_returns_name_and_root(self):
        # {"責務":{"test_add_returns_name_and_root":"add の戻り値が name と root を持つことを確かめる"},"処理":["一件登録して戻り値を見る"],"引数":{},"戻り値":{},"副作用":{}}
        got = local_profiles.add(self.store, "花子", self.root_a)
        self.assertEqual(got, {"name": "花子", "root": os.path.abspath(self.root_a)})

    def test_duplicate_name_is_rejected(self):
        # {"責務":{"test_duplicate_name_is_rejected":"同じ名前の二度目の登録を ValueError にし、一覧が変わらないことを確かめる"},"処理":["同じ名前で二回 add する","二回目が ValueError で、一覧が一件のままであることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        local_profiles.add(self.store, "太郎", self.root_a)
        with self.assertRaises(ValueError):
            local_profiles.add(self.store, "太郎", self.root_b)
        self.assertEqual(len(local_profiles.list_all(self.store)), 1)
        self.assertEqual(local_profiles.root_of(self.store, "太郎"), os.path.abspath(self.root_a))

    def test_missing_root_is_rejected(self):
        # {"責務":{"test_missing_root_is_rejected":"存在しないフォルダ・空・文字列でない保存先を ValueError にすることを確かめる"},"処理":["存在しないパス・空・None を順に登録する","保存ファイルが作られないことを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        missing = os.path.join(self._tmp.name, "nope")
        for root in [missing, "", None]:
            with self.subTest(root=root), self.assertRaises(ValueError):
                local_profiles.add(self.store, "太郎", root)
        self.assertFalse(os.path.exists(self.store))

    def test_invalid_names_are_rejected(self):
        # {"責務":{"test_invalid_names_are_rejected":"空・記号・空白・文字列でない名前を ValueError にすることを確かめる"},"処理":["不正な名前を順に登録する"],"引数":{},"戻り値":{},"副作用":{}}
        bad = ["", " ", "太郎!", "a b", "a_b", "a-b", "名前@", "a.b", None, 1]
        for name in bad:
            with self.subTest(name=name), self.assertRaises(ValueError):
                local_profiles.add(self.store, name, self.root_a)
        self.assertEqual(local_profiles.list_all(self.store), [])

    def test_name_length_boundary(self):
        # {"責務":{"test_name_length_boundary":"20 文字は通り、21 文字は ValueError になることを確かめる"},"処理":["20 文字の名前を登録する","21 文字の名前を登録して例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        local_profiles.add(self.store, "a" * 20, self.root_a)
        self.assertEqual(local_profiles.root_of(self.store, "a" * 20), os.path.abspath(self.root_a))
        with self.assertRaises(ValueError):
            local_profiles.add(self.store, "a" * 21, self.root_b)

    def test_name_length_boundary_japanese(self):
        # {"責務":{"test_name_length_boundary_japanese":"日本語の 20 文字は通り、21 文字は ValueError になることを確かめる"},"処理":["20 文字の漢字の名前を登録する","21 文字で例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        local_profiles.add(self.store, "漢" * 20, self.root_a)
        with self.assertRaises(ValueError):
            local_profiles.add(self.store, "漢" * 21, self.root_b)

    def test_root_of_unknown_name_raises_key_error(self):
        # {"責務":{"test_root_of_unknown_name_raises_key_error":"未登録の名前で KeyError になることを確かめる"},"処理":["未登録の名前で root_of を呼ぶ"],"引数":{},"戻り値":{},"副作用":{}}
        local_profiles.add(self.store, "太郎", self.root_a)
        with self.assertRaises(KeyError):
            local_profiles.root_of(self.store, "次郎")

    def test_missing_store_reads_as_empty(self):
        # {"責務":{"test_missing_store_reads_as_empty":"保存ファイルが無いとき一覧は空で、root_of は KeyError になり、ファイルを作らないことを確かめる"},"処理":["list_all と root_of を呼ぶ","ファイルが作られていないことを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        self.assertEqual(local_profiles.list_all(self.store), [])
        with self.assertRaises(KeyError):
            local_profiles.root_of(self.store, "太郎")
        self.assertFalse(os.path.exists(self.store))

    def test_broken_store_is_not_overwritten(self):
        # {"責務":{"test_broken_store_is_not_overwritten":"壊れた保存ファイルで ValueError にし、内容を書き換えないことを確かめる"},"処理":["壊れた JSON を書く","add と list_all と root_of の例外を確かめる","中身が変わらないことを確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダの保存ファイルを書く"}}
        broken = "{ not json"
        with open(self.store, "w", encoding="utf-8") as f:
            f.write(broken)
        with self.assertRaises(ValueError):
            local_profiles.add(self.store, "太郎", self.root_a)
        with self.assertRaises(ValueError):
            local_profiles.list_all(self.store)
        with self.assertRaises(ValueError):
            local_profiles.root_of(self.store, "太郎")
        with open(self.store, encoding="utf-8") as f:
            self.assertEqual(f.read(), broken)

    def test_wrong_shape_and_duplicates_are_rejected(self):
        # {"責務":{"test_wrong_shape_and_duplicates_are_rejected":"形が違う・名前が重複する保存ファイルを ValueError にすることを確かめる"},"処理":["不正な内容を書いて list_all の例外を確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダの保存ファイルを書く"}}
        shapes = [
            {"profiles": 1},
            {"profiles": [{"name": "太郎", "root": 5}]},
            {"profiles": [{"name": "", "root": "x"}]},
            {"profiles": [{"name": "太郎", "root": "x"}, {"name": "太郎", "root": "y"}]},
            [1, 2],
        ]
        for shape in shapes:
            with open(self.store, "w", encoding="utf-8") as f:
                json.dump(shape, f, ensure_ascii=False)
            with self.subTest(shape=shape), self.assertRaises(ValueError):
                local_profiles.list_all(self.store)


if __name__ == "__main__":
    unittest.main()
