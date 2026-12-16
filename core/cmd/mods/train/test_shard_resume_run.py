# shard_resume_run（U5103）の試験。標準ライブラリの unittest だけを使う。試験は一時ディレクトリだけに書く。
# {"責務":{"module":"writing の目次の再開で、残すものは残し足りないものだけを作り直し、complete に更新することを試験する"}}
import os
import tempfile
import unittest

import shard_atomic_write
import shard_read
import shard_resume_run
from shard_manifest import build_manifest, sha256_file
from shard_plan import plan_shards
from shard_write import write_manifest_file


class ResumeWritingTest(unittest.TestCase):
    # {"責務":{"ResumeWritingTest":"resume_writing の残す・作り直す・完了の判定と、不正な入力の拒否を一時ディレクトリで試験する"}}

    # 試験の前に、1 番目だけ正しく書けた writing の状態を作る（2 番目は無く、3 番目は内容が違う）
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = os.path.join(self._tmp.name, "out")
        os.makedirs(self.dir)
        self.plan = plan_shards([("embed", 3), ("layer0", 3), ("head", 3)])
        names = [p["filename"] for p in self.plan]
        shard_atomic_write.atomic_write_shard(os.path.join(self.dir, names[0]), b"aaa")
        # 3 番目は目次の記録（ccc）と違う内容（zzz）にして、不一致として扱わせる
        shard_atomic_write.atomic_write_shard(os.path.join(self.dir, names[2]), b"zzz")
        writing = build_manifest(
            self.plan, "digest-1", {"arch": "gru"},
            {names[0]: sha256_bytes(b"aaa"), names[2]: sha256_bytes(b"ccc")},
            status="writing")
        write_manifest_file(self.dir, writing)
        self.contents = {"00002": b"bbb", "00003": b"ccc"}

    # 試験の後に一時ディレクトリを消す
    def tearDown(self):
        self._tmp.cleanup()

    # 試験名: keeps_matching_and_rebuilds_missing_and_mismatched
    def test_keeps_matching_and_rebuilds_missing_and_mismatched(self):
        # 一致する 1 番目は残し、無い 2 番目と不一致の 3 番目だけを作り直す。終われば complete になる
        result = shard_resume_run.resume_writing(self.dir, lambda e: self.contents[e["number"]])
        self.assertEqual(result["kept"], ["00001"])
        self.assertEqual(result["rebuilt"], ["00002", "00003"])
        self.assertEqual(result["status"], "complete")
        # 再開の後の保存先は、読み込みの検査を通る
        values = [s["data"] for s in shard_read.read_shards(self.dir)]
        self.assertEqual(values, [b"aaa", b"bbb", b"ccc"])

    # 試験名: rebuild_fn_receives_only_the_shards_to_rebuild
    def test_rebuild_fn_receives_only_the_shards_to_rebuild(self):
        # 作り直し関数は、残すシャードを受け取らず、作り直すシャードの項目だけを受け取る
        seen = []

        def rebuild(entry):
            seen.append(entry["number"])
            return self.contents[entry["number"]]

        shard_resume_run.resume_writing(self.dir, rebuild)
        self.assertEqual(seen, ["00002", "00003"])

    # 試験名: wrong_size_from_rebuild_raises_value_error
    def test_wrong_size_from_rebuild_raises_value_error(self):
        # 目次と大きさが違う内容を返したら、ValueError にする
        with self.assertRaises(ValueError):
            shard_resume_run.resume_writing(self.dir, lambda e: b"too long content")

    # 試験名: rejects_complete_manifest_and_bad_arguments
    def test_rejects_complete_manifest_and_bad_arguments(self):
        # 呼び出せない関数や空のフォルダは拒否する
        with self.assertRaises(ValueError):
            shard_resume_run.resume_writing(self.dir, "not callable")
        with self.assertRaises(ValueError):
            shard_resume_run.resume_writing("", lambda e: b"")
        # 既に complete の目次は、再開の対象ではないので拒否する
        shard_resume_run.resume_writing(self.dir, lambda e: self.contents[e["number"]])
        with self.assertRaises(ValueError):
            shard_resume_run.resume_writing(self.dir, lambda e: self.contents[e["number"]])

    # 試験名: non_bytes_rebuild_result_raises_value_error
    def test_non_bytes_rebuild_result_raises_value_error(self):
        # 作り直し関数が bytes 以外（文字列）を返したら ValueError にする
        with self.assertRaises(ValueError):
            shard_resume_run.resume_writing(self.dir, lambda e: "bbb")


# {"責務":{"sha256_bytes":"バイト列の sha256 を小文字 16 進で返す（試験の期待値を作る補助）"},
#  "引数":{"data":"バイト列"},
#  "戻り値":{"digest":"小文字 16 進 64 桁"}}
def sha256_bytes(data):
    import hashlib
    return hashlib.sha256(data).hexdigest()


if __name__ == "__main__":
    unittest.main()
