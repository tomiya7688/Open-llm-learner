# wire_ckpt_name（utility_ckpt_name_op・W23）の試験。標準ライブラリの unittest だけを使う。
# {"責務": "チェックポイント名の配信 op の入出力と、不正入力の拒否を試験する"}
import unittest

from wire_ckpt_name import OP_NAME, run


class WireCkptNameTest(unittest.TestCase):
    # {"責務": "run の正常系と異常系を試験する"}

    # 試験名: 操作名は設計書どおりの値である
    def test_op_name_is_fixed(self):
        # 登録側が参照する名前なので、値の変更を検出する
        self.assertEqual(OP_NAME, "utility_ckpt_name_op")

    # 試験名: 既存名が空なら最初の名前を返す
    def test_empty_list_gives_first_name(self):
        # 既存の名前が無い時は ckpt-0001 から始まる
        self.assertEqual(run({"existing_names": []}), {"name": "ckpt-0001"})

    # 試験名: 最大の番号の次を返す
    def test_next_after_largest_number(self):
        # 途中の欠番があっても最大値の次を返す
        result = run({"existing_names": ["ckpt-0001", "ckpt-0007", "ckpt-0003"]})
        self.assertEqual(result, {"name": "ckpt-0008"})

    # 試験名: 関係のない名前は無視する
    def test_unrelated_names_are_ignored(self):
        # 接頭辞や桁数が違う名前は連番の対象外
        result = run({"existing_names": ["readme.md", "ckpt-12", "ckpt-00012", "model.pt"]})
        self.assertEqual(result, {"name": "ckpt-0001"})

    # 試験名: 接頭辞と 4 桁の後に別の文字が続く名前は数える
    def test_name_with_suffix_is_counted(self):
        # ckpt-0003.pt のような拡張子付きの名前も番号 3 として扱う
        result = run({"existing_names": ["ckpt-0003.pt"]})
        self.assertEqual(result, {"name": "ckpt-0004"})

    # 試験名: 番号が上限 9999 の時は次の名前を作れず ValueError
    def test_over_limit_raises_value_error(self):
        # 9999 の次は 4 桁に収まらないので拒否する
        with self.assertRaises(ValueError):
            run({"existing_names": ["ckpt-9999"]})

    # 試験名: params が dict でなければ TypeError
    def test_non_dict_params_raises_type_error(self):
        # リストや文字列では existing_names を取り出せないので拒否する
        with self.assertRaises(TypeError):
            run(["ckpt-0001"])
        with self.assertRaises(TypeError):
            run("ckpt-0001")

    # 試験名: existing_names が無ければ TypeError
    def test_missing_existing_names_raises_type_error(self):
        # 既定値で埋めず、キーが無いことを伝える
        with self.assertRaises(TypeError):
            run({})

    # 試験名: existing_names の型や要素の型が不正なら TypeError
    def test_invalid_existing_names_raises_type_error(self):
        # 文字列そのものや、要素に str 以外が混じる時は拒否する
        with self.assertRaises(TypeError):
            run({"existing_names": "ckpt-0001"})
        with self.assertRaises(TypeError):
            run({"existing_names": ["ckpt-0001", 2]})

    # 試験名: 入力の辞書と list を変更しない
    def test_input_is_not_modified(self):
        # 呼び出し前後で同じ内容であることを確かめる
        names = ["ckpt-0002"]
        params = {"existing_names": names}
        run(params)
        self.assertEqual(names, ["ckpt-0002"])
        self.assertEqual(params, {"existing_names": ["ckpt-0002"]})


if __name__ == "__main__":
    unittest.main()
