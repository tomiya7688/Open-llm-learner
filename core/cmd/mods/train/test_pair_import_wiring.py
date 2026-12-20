# 対訳の取り込みへの check_pairs の配線（W11）の試験。既定は従来どおりで、pair_check を真にした時だけ検査を通ることを確かめる。
# {"責務":{"module":"pair_check の既定・opt-in・除外・全除外の ValueError を確かめる。parallel_pair_check は偽物で差し替える（D08 の実物は別試験）"},
#  "補足":"実物の parallel_pair_check.py が入った後も、この試験は差し替えで動く。実物との整合は別途確かめる"}
import json
import os
import shutil
import sys
import tempfile
import types
import unittest
from unittest import mock

import seq2seq

PAIRS = [("abc", "cba"), ("aab", "baa"), ("bca", "acb"), ("cab", "bac")]


# 偽の parallel_pair_check を作る。src が "bad" で始まる組を errors に列挙する（行番号は 1 始まり）。
# {"責務":{"_fake_module":"check_pairs の偽物を持つ module を作る"},
#  "戻り値":{"module":"check_pairs を持つ types.ModuleType"},
#  "副作用":{"ファイル":"なし"},"エラー":[]}
def _fake_module():
    module = types.ModuleType("parallel_pair_check")

    # 偽の検査。先頭が "bad" の原文の組を「N 件目: ...」の問題として返す（実物と同じ形）
    # {"責務":{"check_pairs":"偽の検査"},"引数":{"pairs":"(原文, 訳文) の列"},
    #  "戻り値":{"問題の一覧":"「N 件目: ...」の文字列のリスト（N は 1 始まり）"},"副作用":{"ファイル":"なし"},"エラー":[]}
    def check_pairs(pairs):
        return ["%d 件目: 偽の不正" % i for i, (s, _t) in enumerate(pairs, start=1) if s.startswith("bad")]

    module.check_pairs = check_pairs
    return module


# 試験の JSONL を一時フォルダに書く。
# {"責務":{"_write_jsonl":"対の列を input・output の JSONL に書く"},
#  "引数":{"path":"書き先","pairs":"(入力, 出力) の列"},"戻り値":"なし",
#  "副作用":{"ファイル":"path に書く"},"エラー":[]}
def _write_jsonl(path, pairs):
    with open(path, "w", encoding="utf-8") as f:
        for s, t in pairs:
            f.write(json.dumps({"input": s, "output": t}, ensure_ascii=False) + "\n")


# 実物の parallel_pair_check（D08）で、空の訳文と長さ比の超過が除かれることを確かめる。
# {"責務":{"test_read_pairs_checked_with_real_module":"実物の check_pairs の問題番号で組を除くことを確かめる"}}
def _real_check_case(tmp, data):
    _write_jsonl(data, [("abc", "x"), ("a" * 10, "b"), ("cab", "z"), ("cab", "z")])
    saved = sys.modules.pop("parallel_pair_check", None)
    try:
        return seq2seq.read_pairs_checked(data)
    finally:
        _restore_module("parallel_pair_check", saved)


# 差し替えた module を元に戻す（None なら取り除く）。
# {"責務":{"_restore_module":"sys.modules の指定の名前を、保存していた値に戻す"},
#  "引数":{"name":"module 名","saved":"元の値（無ければ None）"},"戻り値":"なし",
#  "副作用":{"ファイル":"なし"},"エラー":[]}
def _restore_module(name, saved):
    if saved is None:
        sys.modules.pop(name, None)
    else:
        sys.modules[name] = saved


# {"責務":{"PairImportWiringTest":"対訳の検査の配線（W11）の試験群"}}
class PairImportWiringTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダと偽の parallel_pair_check を用意する"},"副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.data = os.path.join(self.tmp, "pairs.jsonl")
        self.out = os.path.join(self.tmp, "out")
        # sys.modules 全体を戻す mock.patch.dict は使わない（途中で読んだ torch の部品が消えて二重登録で止まるため）
        self.addCleanup(_restore_module, "parallel_pair_check", sys.modules.pop("parallel_pair_check", None))
        sys.modules["parallel_pair_check"] = _fake_module()

    # {"責務":{"tearDown":"一時フォルダを消す"},"副作用":{"ファイル":"一時フォルダを削除する"}}
    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # {"責務":{"test_flag_default_is_false":"pair_check は既定で偽、真偽値以外は ValueError"}}
    def test_flag_default_is_false(self):
        self.assertFalse(seq2seq._pair_check_flag({}))
        self.assertTrue(seq2seq._pair_check_flag({"pair_check": True}))
        self.assertFalse(seq2seq._pair_check_flag({"pair_check": False}))
        with self.assertRaises(ValueError):
            seq2seq._pair_check_flag({"pair_check": "yes"})
        with self.assertRaises(ValueError):
            seq2seq._pair_check_flag({"pair_check": 1})

    # {"責務":{"test_read_pairs_checked_drops_bad_pairs":"検査で問題とされた組だけを除き、残りの順を保つ"}}
    def test_read_pairs_checked_drops_bad_pairs(self):
        _write_jsonl(self.data, [("abc", "x"), ("bad1", "y"), ("cab", "z")])
        kept = seq2seq.read_pairs_checked(self.data)
        self.assertEqual(kept, [("abc", "x"), ("cab", "z")])

    # {"責務":{"test_read_pairs_checked_all_dropped_raises":"全部が除かれた時は ValueError にする"}}
    def test_read_pairs_checked_all_dropped_raises(self):
        _write_jsonl(self.data, [("bad1", "x"), ("bad2", "y")])
        with self.assertRaises(ValueError):
            seq2seq.read_pairs_checked(self.data)

    # {"責務":{"test_with_real_module":"実物の check_pairs で空の訳文と長さ比の超過が除かれる"}}
    def test_with_real_module(self):
        kept = _real_check_case(self.tmp, self.data)
        self.assertEqual(kept, [("abc", "x"), ("cab", "z")])

    # {"責務":{"test_default_does_not_use_checked_path":"既定（pair_check なし）では検査の経路を通らない"}}
    def test_default_does_not_use_checked_path(self):
        _write_jsonl(self.data, PAIRS * 2)
        with mock.patch.object(seq2seq, "read_pairs_checked", side_effect=AssertionError("既定で検査を通した")):
            res = seq2seq.seq2seq_train({"dataset": self.data, "out_dir": self.out, "epochs": 1, "d_model": 16, "seed": 1})
        self.assertEqual(res["pairs"], len(PAIRS) * 2)

    # {"責務":{"test_opt_in_trains_on_kept_pairs":"pair_check を真にすると、除かれた組を除いて学習する"}}
    def test_opt_in_trains_on_kept_pairs(self):
        _write_jsonl(self.data, PAIRS + [("bad1", "q")])
        res = seq2seq.seq2seq_train({"dataset": self.data, "out_dir": self.out, "epochs": 1, "d_model": 16, "seed": 1, "pair_check": True})
        self.assertEqual(res["pairs"], len(PAIRS))


if __name__ == "__main__":
    unittest.main()
