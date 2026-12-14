# 補助機能の三つの op（U2804）の試験。正常系、入力の型違い、ValueError から trainer.InputError への変換、許可リストと登録の両方に名前があることを確かめる。
# {"責務":{"test_assist_ops":"三つの op を部品の関数の結果と、学習の要求の許可リスト（LEARN_OPS）と登録（OPS）の両方で確かめる"},
#  "処理":["各 op を正しい要求で呼び、結果の形を確かめる","型違いと部品の ValueError が trainer.InputError になることを確かめる","LEARN_OPS と assist_ops.OPS に三つの名前があることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

# 補助機能の三つの op の名前（U2804）
ASSIST_NAMES = ("utility_speaker_turns", "utility_one_hand_order", "utility_annotation_layout")


class AssistOpsTest(unittest.TestCase):
    # {"責務":{"AssistOpsTest":"三つの補助機能の op の正常系と、引数の誤りの拒否を確かめる"},"処理":["各 op を正しい要求で呼び、結果の形を確かめる","誤った要求で trainer.InputError になることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_speaker_turns_merges_same_speaker(self):
        # {"責務":{"test_speaker_turns_merges_same_speaker":"同じ話者が続く発言が一区間にまとまり、区間の終了が次の開始になることを確かめる"},"処理":["A・A・B の三発言を渡す","turns の区間数と中身を見る"],"引数":{},"戻り値":{},"副作用":{}}
        req = {"utterances": [
            {"speaker": "A", "start": 0, "text": "x"},
            {"speaker": "A", "start": 1, "text": "y"},
            {"speaker": "B", "start": 2, "text": "z"},
        ]}
        res = assist_ops.utility_speaker_turns_op(req)
        self.assertEqual(res, {"turns": [
            {"speaker": "A", "start": 0, "end": 2, "text": "x\ny"},
            {"speaker": "B", "start": 2, "end": 2, "text": "z"},
        ]})

    def test_speaker_turns_empty_list(self):
        # {"責務":{"test_speaker_turns_empty_list":"空の列は空の turns になることを確かめる"},"処理":["空の utterances を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        self.assertEqual(assist_ops.utility_speaker_turns_op({"utterances": []}), {"turns": []})

    def test_speaker_turns_rejects_bad_types(self):
        # {"責務":{"test_speaker_turns_rejects_bad_types":"utterances が列でない時と発言の形が違う時の拒否を確かめる"},"処理":["文字列の utterances を渡す","項目が無い要求を渡す","発言が辞書でない要求を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_speaker_turns_op({"utterances": "abc"})
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_speaker_turns_op({})
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_speaker_turns_op({"utterances": ["not a dict"]})

    def test_speaker_turns_converts_value_error(self):
        # {"責務":{"test_speaker_turns_converts_value_error":"開始秒が昇順でない時の ValueError が trainer.InputError になることを確かめる"},"処理":["開始秒が逆転した発言を渡す","InputError になることを見る"],"引数":{},"戻り値":{},"副作用":{}}
        req = {"utterances": [
            {"speaker": "A", "start": 5, "text": ""},
            {"speaker": "A", "start": 1, "text": ""},
        ]}
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_speaker_turns_op(req)

    def test_one_hand_order_right_and_left(self):
        # {"責務":{"test_one_hand_order_right_and_left":"右利きは優先度の高い順、左利きは反転した順になることを確かめる"},"処理":["二つの操作を right と left で呼ぶ","names の並びを見る"],"引数":{},"戻り値":{},"副作用":{}}
        actions = [{"name": "a", "priority": 1}, {"name": "b", "priority": 3}]
        self.assertEqual(assist_ops.utility_one_hand_order_op({"actions": actions, "handedness": "right"}),
                         {"names": ["b", "a"]})
        self.assertEqual(assist_ops.utility_one_hand_order_op({"actions": actions, "handedness": "left"}),
                         {"names": ["a", "b"]})

    def test_one_hand_order_rejects_bad_types(self):
        # {"責務":{"test_one_hand_order_rejects_bad_types":"actions が列でない時と handedness が文字列でない時の拒否を確かめる"},"処理":["actions に文字列を渡す","handedness に数を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_one_hand_order_op({"actions": "ab", "handedness": "right"})
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_one_hand_order_op({"actions": [], "handedness": 1})

    def test_one_hand_order_converts_value_error(self):
        # {"責務":{"test_one_hand_order_converts_value_error":"未知の利き手と優先度の誤りが trainer.InputError になることを確かめる"},"処理":["handedness に both を渡す","priority に真偽値を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        actions = [{"name": "a", "priority": 1}]
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_one_hand_order_op({"actions": actions, "handedness": "both"})
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_one_hand_order_op(
                {"actions": [{"name": "a", "priority": True}], "handedness": "right"})

    def test_annotation_layout_shifts_overlap(self):
        # {"責務":{"test_annotation_layout_shifts_overlap":"重なる注釈が下へずれて配置されることを確かめる"},"処理":["同じ位置の二つの注釈を渡す","placed の座標と placed の値を見る"],"引数":{},"戻り値":{},"副作用":{}}
        req = {"width": 100, "height": 100, "annotations": [
            {"id": "p", "x": 10, "y": 10, "w": 20, "h": 10},
            {"id": "q", "x": 10, "y": 10, "w": 20, "h": 10},
        ]}
        res = assist_ops.utility_annotation_layout_op(req)
        self.assertEqual(res, {"placed": [
            {"id": "p", "x": 10, "y": 10, "placed": True},
            {"id": "q", "x": 10, "y": 20, "placed": True},
        ]})

    def test_annotation_layout_rejects_bad_types(self):
        # {"責務":{"test_annotation_layout_rejects_bad_types":"幅が文字列・真偽値・高さの欠落、annotations が列でない時の拒否を確かめる"},"処理":["width に文字列を渡す","width に真偽値を渡す","height を欠く要求を渡す","annotations に辞書を渡す"],"引数":{},"戻り値":{},"副作用":{}}
        ann = [{"id": "a", "x": 0, "y": 0, "w": 1, "h": 1}]
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_annotation_layout_op({"width": "100", "height": 100, "annotations": ann})
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_annotation_layout_op({"width": True, "height": 100, "annotations": ann})
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_annotation_layout_op({"width": 100, "annotations": ann})
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_annotation_layout_op({"width": 100, "height": 100, "annotations": {}})

    def test_annotation_layout_converts_value_error(self):
        # {"責務":{"test_annotation_layout_converts_value_error":"幅が正でない時と id が重複した時の ValueError が trainer.InputError になることを確かめる"},"処理":["幅に 0 を渡す","同じ id の注釈を二つ渡す"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_annotation_layout_op({"width": 0, "height": 100, "annotations": []})
        dup = [{"id": "a", "x": 0, "y": 0, "w": 1, "h": 1}, {"id": "a", "x": 2, "y": 2, "w": 1, "h": 1}]
        with self.assertRaises(trainer.InputError):
            assist_ops.utility_annotation_layout_op({"width": 100, "height": 100, "annotations": dup})

    def test_names_are_allowed_and_registered(self):
        # {"責務":{"test_names_are_allowed_and_registered":"三つの名前が学習の要求の許可リストと登録の両方に入っていることを確かめる"},"処理":["LEARN_OPS に三つの名前があるかを見る","assist_ops.OPS に三つの名前があり、関数が呼べることを見る"],"引数":{},"戻り値":{},"副作用":{}}
        for name in ASSIST_NAMES:
            self.assertIn(name, serve_main.LEARN_OPS, name)
            self.assertIn(name, assist_ops.OPS, name)
            self.assertTrue(callable(assist_ops.OPS[name]))
        self.assertEqual(sorted(assist_ops.OPS), sorted(ASSIST_NAMES))


if __name__ == "__main__":
    unittest.main()
