#!/usr/bin/env python3
# HF 取り込みの GQA・分割 safetensors・tie_word_embeddings の試験（U460・U461）。小さな偽のファイルだけを使う。
# {"責務":{"OpenWeightsGqaShardsTest":"KV の複製と HF の GQA 注意の数値一致、分割の読み込みと欠けの拒否、重みの共有を確かめる"},
#  "処理":["偽の GQA の重みを作る","取り込み結果を HF の repeat_kv と比べる","分割・欠け・形の不一致を試す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import open_weights  # noqa: E402
import trainer  # noqa: E402
from test_open_weights import D, HEADS, HF_CFG, LAYERS, _hf_state  # noqa: E402

KV = 1  # HEADS=2 に対し KV 頭 1（頭の次元 8）


# {"責務":{"_gqa_state":"k・v を（KV*hd, D）にした GQA の偽の重みを作る"},"引数":{"seed":"乱数の種"},"戻り値":{"state":"HF の重み"}}
def _gqa_state(seed=0):
    s = _hf_state(seed)
    g = torch.Generator().manual_seed(seed + 7)
    hd = D // HEADS
    for i in range(LAYERS):
        for n in ("k_proj", "v_proj"):
            s[f"model.layers.{i}.self_attn.{n}.weight"] = torch.randn(KV * hd, D, generator=g) * 0.1
    return s


class OpenWeightsGqaShardsTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.cfg = dict(HF_CFG, num_key_value_heads=KV)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def _write(self, state, cfg=None, shards=None):
        # {"責務":{"_write":"HF の形のフォルダを作る（shards があれば分割 safetensors と index.json）"},
        #  "引数":{"state":"重み","cfg":"設定","shards":"ファイル名→重み名の列の辞書"},"戻り値":{"path":"フォルダ"}}
        from safetensors.torch import save_file
        hf = self.root / "hf"
        hf.mkdir(exist_ok=True)
        (hf / "config.json").write_text(json.dumps(cfg or self.cfg), encoding="utf-8")
        if shards is None:
            save_file({k: v.contiguous() for k, v in state.items()}, str(hf / "model.safetensors"))
        else:
            wmap = {}
            for fname, keys in shards.items():
                save_file({k: state[k].contiguous() for k in keys}, str(hf / fname))
                wmap.update({k: fname for k in keys})
            (hf / "model.safetensors.index.json").write_text(json.dumps({"weight_map": wmap}), encoding="utf-8")
        return hf

    def _import(self, hf, name="out"):
        # {"責務":{"_import":"取り込んで出力先を返す"},"戻り値":{"path":"出力先"}}
        out = self.root / name
        open_weights.import_open_weights({"hf_dir": str(hf), "out_dir": str(out), "context": 8})
        return out

    def test_expand_kv_rows_matches_repeat_kv(self):
        # {"責務":{"test_expand_kv_rows_matches_repeat_kv":"複製した行は、KV 頭を group 回ずつ並べる（HF の repeat_kv と同じ）"}}
        w = torch.arange(2 * 4 * 3, dtype=torch.float32).reshape(8, 3)  # kv=2, hd=4
        got = open_weights.expand_kv_rows(w, 6, 2)
        self.assertEqual(tuple(got.shape), (24, 3))
        for h in range(6):
            self.assertTrue(torch.equal(got[h * 4:(h + 1) * 4], w[(h // 3) * 4:(h // 3 + 1) * 4]))

    def test_gqa_attention_matches_hf_reference(self):
        # {"責務":{"test_gqa_attention_matches_hf_reference":"取り込んだ多頭の注意の出力が、HF の GQA（半分割の RoPE・repeat_kv）の出力と一致する"}}
        state = _gqa_state()
        out = self._import(self._write(state))
        model, cfg, _ = trainer.load_model(str(out), "cpu")
        self.assertEqual(cfg["source_n_kv_head"], KV)
        blk = model.blocks[0]
        hd, t = D // HEADS, 5
        h = torch.randn(1, t, D)
        p = "model.layers.0.self_attn."
        a = blk.attn_norm(h)
        # HF 側の参照計算
        q = (a @ state[p + "q_proj.weight"].T).view(1, t, HEADS, hd).transpose(1, 2)
        k = (a @ state[p + "k_proj.weight"].T).view(1, t, KV, hd).transpose(1, 2)
        v = (a @ state[p + "v_proj.weight"].T).view(1, t, KV, hd).transpose(1, 2)
        inv = 1.0 / (10000.0 ** (torch.arange(0, hd, 2, dtype=torch.float32) / hd))
        ang = torch.arange(t, dtype=torch.float32)[:, None] * inv[None, :]
        cos, sin = torch.cat([ang.cos()] * 2, -1), torch.cat([ang.sin()] * 2, -1)
        rot = lambda x: torch.cat([-x[..., hd // 2:], x[..., :hd // 2]], -1)  # noqa: E731
        q, k = q * cos + rot(q) * sin, k * cos + rot(k) * sin
        k, v = k.repeat_interleave(HEADS // KV, dim=1), v.repeat_interleave(HEADS // KV, dim=1)
        want = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        # この MOD 側
        c, s = trainer.rope_angles(t, hd, "cpu")
        self.assertEqual(tuple(blk.k.weight.shape), (KV * hd, D))  # 複製しない（U472）
        heads_of = lambda lin, n: lin(a).view(1, t, n, hd).transpose(1, 2)  # noqa: E731
        k2 = trainer.apply_rope(heads_of(blk.k, KV), c, s).repeat_interleave(HEADS // KV, dim=1)
        v2 = heads_of(blk.v, KV).repeat_interleave(HEADS // KV, dim=1)
        got = F.scaled_dot_product_attention(trainer.apply_rope(heads_of(blk.q, HEADS), c, s), k2, v2, is_causal=True)
        # q・k は同じ並び替えを受けるため内積は変わらず、v は元の並びのまま。出力は直接比べられる
        self.assertTrue(torch.allclose(got.transpose(1, 2).reshape(1, t, D), want.transpose(1, 2).reshape(1, t, D), atol=1e-5))

    def test_gqa_kept_not_replicated(self):
        # {"責務":{"test_gqa_kept_not_replicated":"GQA の k・v は KV の頭数のまま残り、config.json に n_kv_head が入る。多頭注意は従来どおり n_kv_head を書かない"}}
        out = self._import(self._write(_gqa_state()))
        cfgj = json.loads((out / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfgj["n_kv_head"], KV)
        self.assertEqual(cfgj["source_n_kv_head"], KV)
        state = torch.load(out / "model.pt", weights_only=True)
        self.assertEqual(tuple(state["blocks.0.k.weight"].shape), (KV * (D // HEADS), D))
        mha = self._import(self._write(_hf_state(), dict(HF_CFG)), "mha")
        self.assertNotIn("n_kv_head", json.loads((mha / "config.json").read_text(encoding="utf-8")))

    def test_output_matches_replicated_import(self):
        # {"責務":{"test_output_matches_replicated_import":"複製しない成果物の出力は、複製版（expand_kv）の出力と一致する。複製版も従来どおり読める"}}
        hf = self._write(_gqa_state(3))
        kept = self._import(hf, "kept")
        out = self.root / "expanded"
        open_weights.import_open_weights({"hf_dir": str(hf), "out_dir": str(out), "context": 8, "expand_kv": True})
        cfgj = json.loads((out / "config.json").read_text(encoding="utf-8"))
        self.assertNotIn("n_kv_head", cfgj)  # 従来の複製版と同じ形
        m1, c1, _ = trainer.load_model(str(kept), "cpu")
        m2, c2, _ = trainer.load_model(str(out), "cpu")
        self.assertEqual(c1["n_kv_head"], KV)
        self.assertEqual(tuple(m2.blocks[0].k.weight.shape), (D, D))
        x = torch.randint(0, trainer.VOCAB, (2, 6))
        with torch.no_grad():
            self.assertTrue(torch.allclose(m1(x), m2(x), atol=1e-5))

    def test_expand_kv_must_be_bool(self):
        # {"責務":{"test_expand_kv_must_be_bool":"expand_kv が真偽でなければ拒否する"}}
        with self.assertRaises(trainer.InputError):
            open_weights.import_open_weights({"hf_dir": str(self._write(_gqa_state())), "out_dir": str(self.root / "x"), "expand_kv": "yes"})

    def test_invalid_kv_heads_refused(self):
        # {"責務":{"test_invalid_kv_heads_refused":"頭の数を割り切らない・0 の num_key_value_heads は拒否する"}}
        for bad in (0, 3, True):
            with self.subTest(kv=bad):
                with self.assertRaises(trainer.InputError):
                    open_weights.check_config(dict(HF_CFG, num_key_value_heads=bad))

    def test_kv_shape_mismatch_refused(self):
        # {"責務":{"test_kv_shape_mismatch_refused":"設定の KV 頭数と k の形が合わなければ、理由つきで拒否する"}}
        hf = self._write(_hf_state())  # k は（D, D）のまま
        with self.assertRaises(trainer.InputError) as cm:
            self._import(hf)
        self.assertIn("k_proj", str(cm.exception))

    def test_sharded_safetensors_equals_single_file(self):
        # {"責務":{"test_sharded_safetensors_equals_single_file":"分割しても、一つのファイルと同じ成果物になる"}}
        state = _gqa_state()
        keys = sorted(state)
        single = torch.load(self._import(self._write(state), "a") / "model.pt", weights_only=True)
        (self.root / "hf" / "model.safetensors").unlink()
        hf = self._write(state, shards={"m-1.safetensors": keys[:5], "m-2.safetensors": keys[5:]})
        shard = torch.load(self._import(hf, "b") / "model.pt", weights_only=True)
        self.assertEqual(set(single), set(shard))
        for k in single:
            self.assertTrue(torch.equal(single[k], shard[k]), k)

    def test_missing_shard_file_refused(self):
        # {"責務":{"test_missing_shard_file_refused":"分割ファイルが欠けたら、名前を挙げて拒否する"}}
        state = _gqa_state()
        keys = sorted(state)
        hf = self._write(state, shards={"m-1.safetensors": keys[:5], "m-2.safetensors": keys[5:]})
        (hf / "m-2.safetensors").unlink()
        with self.assertRaises(trainer.InputError) as cm:
            self._import(hf)
        self.assertIn("m-2.safetensors", str(cm.exception))

    def test_index_lists_tensor_absent_from_file_refused(self):
        # {"責務":{"test_index_lists_tensor_absent_from_file_refused":"index にある重みが実ファイルに無ければ拒否する"}}
        state = _gqa_state()
        hf = self._write(state, shards={"m-1.safetensors": sorted(state)})
        idx = hf / "model.safetensors.index.json"
        wmap = json.loads(idx.read_text(encoding="utf-8"))
        wmap["weight_map"]["model.ghost.weight"] = "m-1.safetensors"
        idx.write_text(json.dumps(wmap), encoding="utf-8")
        with self.assertRaises(trainer.InputError) as cm:
            self._import(hf)
        self.assertIn("ghost", str(cm.exception))

    def test_shard_path_escape_refused(self):
        # {"責務":{"test_shard_path_escape_refused":"index がフォルダの外を指す名前は拒否する"}}
        state = _gqa_state()
        hf = self._write(state, shards={"m-1.safetensors": sorted(state)})
        (hf / "model.safetensors.index.json").write_text(
            json.dumps({"weight_map": {"model.norm.weight": "../x.safetensors"}}), encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            self._import(hf)

    def test_tie_word_embeddings_uses_embedding_as_head(self):
        # {"責務":{"test_tie_word_embeddings_uses_embedding_as_head":"tie 指定で lm_head が無くても、head は埋め込みと同じ値になる"}}
        state = _gqa_state()
        del state["lm_head.weight"]
        out = self._import(self._write(state, dict(self.cfg, tie_word_embeddings=True)))
        got = torch.load(out / "model.pt", weights_only=True)
        self.assertTrue(torch.equal(got["head.weight"], got["tok.weight"]))
        self.assertNotEqual(got["head.weight"].data_ptr(), got["tok.weight"].data_ptr())

    def test_missing_head_without_tie_refused(self):
        # {"責務":{"test_missing_head_without_tie_refused":"tie 指定が無く lm_head も無ければ拒否する"}}
        state = _gqa_state()
        del state["lm_head.weight"]
        with self.assertRaises(trainer.InputError) as cm:
            self._import(self._write(state))
        self.assertIn("lm_head", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
