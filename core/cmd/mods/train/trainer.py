# 参照用学習MOD「official.train」の本体（PyTorch）。Go の MOD から `python3 -c` で呼ばれる。
# 入力: 標準入力の JSON（"op" は train / generate / evaluate / export）。大きな入力（長い prompt など）を通すため argv は使わない。
# 出力: 標準出力の "EVENT: " で始まる行は進捗、"RESULT: " で始まる行は最後の結果（JSON）。
# 語彙は UTF-8 のバイト（0〜255）。設計: docs/design/first-language-model-training.md
import array
import json
from collections import Counter
import codecs
import concurrent.futures
import math
import os
import random
import re
import uuid  # 退避の run id（U722）
import threading  # 停止要求の登録簿の排他（U482）

import crf
import rule_recipe
import stopping
import bm25
import composite
import embed_search
import ranker
import agent
import preflight
import hardware
import vram_limit_gate  # 要求の vram_gb（上限）を学習の前に確かめる（Z224）
import atomic_io
import resources
import headroom  # 余力判定（U572・U661）
import idle_window  # 時間枠の形式の検査（U930）
import time_split  # 時間枠ごとの判定（U573・U930）
import resource_modes
import checkpoint_retention
import resume_state_check
import checkpoint_limit  # 保持数と合計容量の上限で削る保存を選ぶ（U3303）
import checkpoint_cap  # 保存のたびに件数・容量の上限で消すものを決める（Z111）
import schedule_gate  # 時間帯による実行・停止の判定（U3801）
import gguf_support_table  # GGUF に書ける構造の対応表（V4105）
import checkpoint_limits  # 保持数・容量の上限で削る名前の判定（U3806）
import timing
import target_json
import bpe_fast
import contract_columns
import dataset_map
import dataset_manifest  # 学習前の manifest 検証（U558）
import openai_compat
import openai_image
import runtime_export
import strata_image
import postprocess
import presets
import textinput
import image_preflight
import split_check
import txt2img
import hybrid
import llama_cpp_setup
import llama_check  # llama.cpp が使えるかの確認（U941）
import runtime_install  # Ollama への取り込みの案内と確認（U951）。取り込みはしない
import moe  # MoE（experts・top-k・router）の層（U545）
import model_fetch
import hybrid_label
import ssm_label
import package
import linear_text
import judgment
import evaltable
import datacheck
import catalog
import strata_judge
import image_label
import ngram_label
import text_cnn_label
import pipeline
import audit_log  # 監査記録（U701）
import audit_view  # 監査記録の閲覧（U1302）
import profile_file  # 設定の単独ファイルへの書き出し・取り込み（U1407）
import regrowth  # Regrowth 段（U659）
import img2txt
import vit_encoder
import txt2img
import contract
import ssm
import s4_arch  # 対角近似の状態空間の言語モデル（学習の arch "s4"、AR01）
import seq2seq  # 系列→系列の Transformer Encoder-Decoder（U650）
import text_cnn
import ngram
import struct
import sys
import time

import unicodedata

import numpy as np  # q8_0 の読み戻し（dequantize_q8_0）に使う（U622）
import torch
import torch.utils.checkpoint
import torch.nn as nn
import torch.nn.functional as F
from graph_entry import apply_graph_to_request  # 任意の graph を構造の設定へ写す（N203）

VOCAB = 256
BPE_SAMPLE_BYTES = 200000  # 統合の規則を学習に使う、学習データ先頭のバイト数
# 種の上限。JSON の数を Go（float64）で正確に受け取れる範囲に収める
MAX_SEED = 2**53 - 1
ARCHES = ("transformer", "lstm", "gru", "llama", "hybrid", "moe", "s4", "hyena", "rwkv", "retnet", "mamba", "xlstm", "mamba2", "ttt", "gated_deltanet", "titans", "rwkv7", "hnet")  # hybrid は線形状態と注意の交互（U463）
# 新しい成果物の前処理（BPE の区切り）。llama.cpp の既定の BPE（GPT-2 形式の区切り）と同じ
PRE_TOKENIZER = "gpt2"
# 学習手法（最適化の方法）。adamw は既定、sgd は運動量つきの確率的勾配降下
METHODS = ("adamw", "sgd")
DEFAULTS = {
    "arch": "transformer",
    "method": "adamw",
    "vocab_merges": 0,
    "d_model": 64,
    "n_layer": 2,
    "n_head": 4,
    "context": 64,
    "steps": 200,
    "batch_size": 16,
    "lr": 3e-3,
    "seed": 0,
    "valid_fraction": 0.1,
    "log_every": 50,
    "patience": 0,
    "eval_every": 50,
    "device": "auto",
    "checkpoint_every": 0,
    "checkpoint_keep_last": 3,  # 定期保存の世代を残す最新の個数（1 以上。U441）
    "checkpoint_max_count": 0,  # 定期保存後に plan_retention で残す世代の件数の上限（0 は上限なし。0 以上の整数）
    "checkpoint_max_total_bytes": 0,  # 定期保存後に plan_retention で残す世代の合計バイトの上限（0 は上限なし。0 以上の整数）
    "checkpoint_retention_apply": False,  # 真の時だけ plan_retention の削除対象を実際に消す（偽は計画を報告するだけ）
    "checkpoint_max_bytes": 0,  # 保存先の checkpoint の合計容量の上限バイト（0 は上限なし。U441）
    "keep_checkpoints": None,  # 定期保存で残す保存の個数（1 以上の整数。省略は個数の上限なし。U3303）
    "checkpoint_keep_best": True,  # 損失が最良の世代を消さない（U441）
    "run_window": None,  # 学習を動かす時間帯 {"start": 時, "end": 時}（0〜23。省略は時間帯なしで従来どおり。U3801）
    "plan_keep_max_count": None,  # 保存後に plan_keep で残す世代の件数（1 以上。省略は何もしない。U3806）
    "plan_keep_max_bytes": None,  # 保存後に plan_keep で残す世代の合計バイト（1 以上。省略は何もしない。U3806）
    "cap_max_count": 0,  # 保存のたびに残す世代の件数の上限（0 以下は無効。Z111）
    "cap_max_bytes": 0,  # 保存のたびに残す世代の合計バイトの上限（0 以下は無効。Z111）
    "retention_max_count": None,  # 保存後に plan_retention で残す世代の件数（1 以上。省略は何もしない。W01）
    "retention_max_bytes": None,  # 保存後に plan_retention で残す世代の合計バイト（1 以上。省略は何もしない。W01）
    "checkpoint_min_free_bytes": 0,  # 保存の直前に必要な保存先の空きバイト（0 は検査なし。U441）
    "resume": False,
    "lora_rank": 0,
    "lora_target": "head",
    "lr_schedule": "constant",
    "runtime_profile": "generic",  # generic（既定）か native（純正Runtime専用の制約で学習する。U269）
    "precision": "fp32",  # 学習の精度（fp32 または bf16 の自動混合精度。bf16 は CPU・GPU で速い）
    "warmup_steps": 0,
    "step_size": None,  # step 規則で学習率を下げる間隔（None は steps の 1/3。1 以上の整数）
    "gamma": 0.5,  # step 規則で、間隔ごとに学習率へ掛ける倍率（0 より大きく 1 以下）
    "threads": 0,  # CPU のスレッド数（0 は既定のまま）
    "nice": 0,  # プロセス優先度を下げる量（os.nice で増やす。0 は変えない。U400）
    "pause_file": resources.default_pause_file(),  # このファイルが現れたらチェックポイントを保存して一時停止する（既定は利用者ごとの置き場所。空を明示すると使わない。U400・U557・U583）
    "ram_limit_mb": 0,  # RAM の上限の目安（MiB）。見積もりが超える時は開始前に拒否（0 は検査しない。U400）
    "grad_accum": 1,  # 勾配を積む回数（実効のバッチは batch_size × grad_accum）
    "tie_weights": False,  # 埋め込みと出力層の重みを共有する（transformer のみ、LoRA と併用不可）
    "grad_checkpoint": False,  # 各層の途中結果を保存せず、逆伝播で計算し直して記憶を減らす（transformer のみ）
    "weight_decay": None,  # 重み減衰（0 以上 1 以下。None は従来どおり adamw が 0.01、sgd が 0。U459）
    "grad_clip": 1.0,  # 勾配のノルムの上限（0 以上の有限な数。0 は切り詰めない。U459）
    "label_smoothing": 0.0,  # 学習の損失の正解ラベルの平滑化（0 以上 1 未満。評価の損失には使わない。U459）
}


# {"責務":{"emit":"進捗を1行の EVENT として標準出力へ出す（Go の MOD が Core へ送る）"},
#  "引数":{"name":"進捗の名前","data":"進捗の中身（JSON にできる値）"}}
def emit(name, data):
    print("EVENT: " + json.dumps({"name": name, "data": data}, ensure_ascii=False), flush=True)


# 学習の進みを残すファイルの名前（成果物のフォルダ直下。一行ずつの JSON。U1322）
PROGRESS_LOG_NAME = "progress.jsonl"


# {"責務":{"append_progress_log":"学習の進み（progress）を成果物のフォルダの progress.jsonl へ一行の JSON として追記する（U1322）"},
#  "処理":["{name: progress, data: 進みの中身} を、改行を含まない一行の JSON にする","out_dir/progress.jsonl の末尾に 1 行追記して閉じる","追記に失敗しても学習は止めず、標準エラーへ警告を出す（標準出力の EVENT は変えない）"],
#  "引数":{"out_dir":"成果物のフォルダ","data":"progress イベントの中身（step・elapsed_seconds など）"},
#  "戻り値":{"型":"なし"},
#  "副作用":{"ファイル":"out_dir/progress.jsonl に 1 行追記する（無ければ作る）"},
#  "エラー":"なし（書けない時は警告のみ。例外は出さない）",
#  "補足":"追記は一行ずつ閉じるので、途中で止まっても前の行は残る。壊れた行は読み出し側（read_progress_log）が飛ばす"}
def append_progress_log(out_dir, data):
    line = json.dumps({"name": "progress", "data": data}, ensure_ascii=False)  # 改行は含まれない（文字列の中の改行は \n に直る）
    try:
        with open(os.path.join(out_dir, PROGRESS_LOG_NAME), "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError as e:
        print(f"警告: 学習の進みを記録できませんでした: {e}", file=sys.stderr, flush=True)


# {"責務":{"read_progress_log":"progress.jsonl から progress の data を古い順に読む。壊れた行・形の違う行は飛ばす（U1322）"},
#  "処理":["ファイルが無ければ空の一覧を返す","各行を JSON として読み、失敗・辞書でない・name が progress でない行は飛ばす","data が辞書の行だけ順に集める"],
#  "引数":{"out_dir":"成果物のフォルダ"},
#  "戻り値":{"progress":"progress の data（辞書）の古い順の一覧。記録が無ければ []"},
#  "副作用":"なし（読むだけ）",
#  "エラー":"なし（読めない行は飛ばす。ファイルを開けない時は空の一覧）"}
def read_progress_log(out_dir):
    path = os.path.join(out_dir, PROGRESS_LOG_NAME)
    progress = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for raw in f:
                try:
                    rec = json.loads(raw)
                except ValueError:
                    continue  # 途中で切れた行や壊れた行は飛ばす
                if not isinstance(rec, dict) or rec.get("name") != "progress":
                    continue
                if isinstance(rec.get("data"), dict):
                    progress.append(rec["data"])
    except OSError:
        return []  # 無い・開けない時は記録が無いものとして扱う
    return progress


# 入力の誤り（利用者が直せる誤り）を表す。Go の MOD は InputError を INVALID_INPUT として返す。
class InputError(ValueError):
    pass


# {"責務":{"fail":"入力の誤りを、理由付きの例外にする"},"引数":{"message":"利用者に示す理由"}}
def fail(message):
    raise InputError(message)


# {"責務":{"is_number":"値が数（整数・小数）か（真偽値は数に数えない）を調べる"},"引数":{"v":"調べる値"},"戻り値":{"ok":"数なら真"}}
def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


# {"責務":{"safe_exp":"損失から perplexity（exp）を計算する。溢れる大きさの損失は学習の失敗として扱う"},
#  "引数":{"loss":"1語彙あたりの損失（自然対数）"},"戻り値":{"ppl":"perplexity"},"エラー":{"RuntimeError":"exp が溢れる大きさの損失"}}
def safe_exp(loss):
    if loss > 700:
        raise RuntimeError("損失が大きすぎて perplexity を計算できません（学習が収束していません）")
    return math.exp(loss)


# {"責務":{"is_int":"値が整数（真偽値は含まない）か調べる"},"引数":{"v":"調べる値"},"戻り値":{"ok":"整数なら真"}}
def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


# {"責務":{"need_str":"文字列の入力が空でないことを検査して返す"},"引数":{"req":"入力","key":"項目名"},"戻り値":{"value":"文字列"}}
def need_str(req, key):
    value = req.get(key)
    if not isinstance(value, str) or value == "":
        fail(f"{key} は空でない文字列で指定してください")
    return value


# {"責務":{"CATALOG":"公式カタログの言語モデルの id と版と arch（照合の表）"},
#  "処理":["small-decoder-generator（カタログ 6・Decoder-only Transformer）は transformer と照合する","rnn-gru-lstm（カタログ 16・RNN/GRU/LSTM）は lstm と照合する"]}
CATALOG = catalog.CATALOG  # 照合の正は catalog.py


# {"責務":{"catalog_match":"Recipe の id が公式カタログの言語モデルなら、その版を返す（arch が違えば入力の誤り）"},
#  "処理":["カタログに無い id は照合しない（None を返す）","カタログの id なら、arch が一致するか確かめる","一致したら id と版を返す"],
#  "引数":{"recipe_id":"Recipe の id（無ければ None）","arch":"最終的な構造（transformer か lstm）"},"戻り値":{"match":"id と版の辞書、または None"},
#  "エラー":"カタログの id と arch が食い違う時は INVALID_INPUT"}
def catalog_match(recipe_id, arch):
    try:
        return catalog.match(recipe_id, arch)
    except ValueError as e:
        fail(str(e))


# {"責務":{"merge_recipe":"Model Recipe の設定（settings）を、要求の値より下の既定として合わせる"},
#  "処理":["recipe が無ければ要求をそのまま返す","recipe は id（空でない文字列）と settings（辞書）を持つことを確かめる","settings の未知のキーは入力の誤りにする","要求に書いた値が recipe の値より優先する"],
#  "引数":{"req":"入力（辞書）"},"戻り値":{"merged":"合わせた入力（辞書）"},"エラー":{"InputError":"recipe の形が違う時・未知のキーがある時"}}
def merge_recipe(req):
    if "recipe" not in req:
        return req
    recipe = req["recipe"]
    if not isinstance(recipe, dict) or not isinstance(recipe.get("id"), str) or not recipe["id"].strip():
        fail("recipe は id（空でない文字列）と settings（辞書）を持つ辞書にしてください")
    part = recipe.get("settings", {})
    if not isinstance(part, dict):
        fail("recipe.settings は辞書にしてください")
    unknown = sorted(k for k in part if k not in DEFAULTS)
    if unknown:
        fail("recipe.settings に未知のキーがあります: " + ", ".join(unknown))
    rest = {k: v for k, v in req.items() if k != "recipe"}
    return {**part, **rest}


# {"責務":{"_check_checkpoint_limits":"利用者が明示した保持数（keep_checkpoints）と合計容量（checkpoint_max_bytes）の上限を検査する（U3303）"},
#  "処理":["どちらも要求に無いか None なら、省略として何もしない","指定されていれば、bool を除く 1 以上の整数だけを通す"],
#  "引数":{"req":"マージ後の要求（辞書）"},"戻り値":"なし（不正なら InputError）",
#  "エラー":"bool・0 以下・整数でない値は InputError（省略すると上限なし）",
#  "補足":"checkpoint_max_bytes の既定値 0（上限なし）は cfg に入るが、要求に明示された 0 はここで拒否する"}
def _check_checkpoint_limits(req):
    # 省略（要求に無い、または None）は上限なしとして通す
    for key in ("keep_checkpoints", "checkpoint_max_bytes"):
        if key not in req or req[key] is None:
            continue
        value = req[key]
        # 真偽値は整数として扱わない。0 以下は「上限なし」と混同しないよう拒否する
        if not is_int(value) or value < 1:
            fail(f"{key} は 1 以上の整数で指定してください（省略すると上限なし）")


# {"責務":{"settings":"要求と Recipe から、学習の設定を作って検査する"},
#  "処理":["Recipe の設定を合わせる","既定の値で埋め、要求の値で上書きする","各値の範囲を検査する"],
#  "引数":{"req":"入力（辞書）"},"戻り値":{"cfg":"検査済みの設定（辞書）"},"エラー":{"InputError":"設定の値が範囲外の時"}}
def settings(req):
    # 使った Recipe の id は成果物に残す（利用者が上書きできないよう、DEFAULTS の外で入れる）
    recipe = req.get("recipe")
    recipe_id = recipe["id"] if isinstance(recipe, dict) and isinstance(recipe.get("id"), str) else None
    req = merge_recipe(req)
    cfg = dict(DEFAULTS)
    for key in DEFAULTS:
        if key in req:
            cfg[key] = req[key]
    cfg["recipe_id"] = recipe_id
    if "n_kv_head" in req:  # 省略可の KV の頭数（U470）。省略時は cfg に入れず、従来の config.json を変えない
        cfg["n_kv_head"] = req["n_kv_head"]
    if "moe" in req:  # arch=moe の専用指定（U545）。他の arch では指定できない
        if cfg["arch"] != "moe":
            fail("moe は arch が moe の時だけ指定できます")
        try:
            cfg["moe"] = moe.check_spec(req["moe"])
        except ValueError as e:
            fail(str(e))
    elif cfg["arch"] == "moe":
        fail("arch が moe の時は moe（目標の総数と有効数、または experts と expert_hidden）を指定してください")
    if cfg["precision"] not in ("fp32", "bf16"):
        raise InputError("precision は fp32 か bf16 にしてください")
    if cfg["runtime_profile"] not in ("generic", "native"):
        raise InputError("runtime_profile は generic か native にしてください")
    if cfg["runtime_profile"] == "native":  # 純正Runtime の上限に収める（U269）
        if cfg["arch"] not in ("transformer", "llama"):
            raise InputError("純正Runtime 向けの学習は transformer か llama だけです")
        if not (1 <= cfg["n_layer"] <= 4) or not (1 <= cfg["d_model"] <= 512):
            raise InputError("純正Runtime 向けは n_layer を 1 から 4、d_model を 512 以下にしてください")
        if cfg["context"] != 256:
            raise InputError("純正Runtime 向けの文脈長は 256 にしてください")
    if not is_int(cfg["threads"]) or not (0 <= cfg["threads"] <= 64):
        fail("threads は 0 から 64 の整数で指定してください（0 は既定）")
    if not is_int(cfg["nice"]) or not (0 <= cfg["nice"] <= 19):
        fail("nice は 0 から 19 の整数で指定してください（0 は変えない）")
    if not isinstance(cfg["pause_file"], str):
        fail("pause_file は文字列で指定してください（空は使わない）")
    if not is_int(cfg["ram_limit_mb"]) or cfg["ram_limit_mb"] < 0:
        fail("ram_limit_mb は 0 以上の整数で指定してください（0 は検査しない）")
    if not is_int(cfg["grad_accum"]) or not (1 <= cfg["grad_accum"] <= 1024):
        fail("grad_accum は 1 から 1024 の整数で指定してください")
    for key in ("tie_weights", "grad_checkpoint"):
        if not isinstance(cfg[key], bool):
            fail(f"{key} は true か false で指定してください")
    if cfg["tie_weights"] and cfg["lora_rank"] > 0:
        fail("tie_weights は LoRA と併用できません（共有した重みに LoRA を当てられないため）")
    if (cfg["tie_weights"] or cfg["grad_checkpoint"]) and cfg["arch"] != "transformer":
        fail("tie_weights と grad_checkpoint は transformer だけで使えます")
    if cfg["lr_schedule"] not in ("constant", "warmup_cosine", "linear", "step"):
        fail("lr_schedule は constant（一定）、warmup_cosine（ウォームアップの後にコサイン減衰）、linear（ウォームアップの後に 0 まで直線減衰）、step（step_size ごとに gamma 倍）のいずれかで指定してください")
    # step 規則の間隔（None は既定の steps の 1/3）と倍率を検査する
    if cfg["step_size"] is not None and (not is_int(cfg["step_size"]) or cfg["step_size"] < 1):
        fail("step_size は 1 以上の整数で指定してください（省略時は steps の 1/3）")
    if not is_number(cfg["gamma"]) or not (0 < cfg["gamma"] <= 1):
        fail("gamma は 0 より大きく 1 以下の数で指定してください")
    if not is_int(cfg["warmup_steps"]) or not (0 <= cfg["warmup_steps"] <= cfg["steps"]):
        fail("warmup_steps は 0 から steps の整数で指定してください")
    if cfg["arch"] not in ARCHES:
        fail("arch は transformer か lstm を指定してください")
    if not is_int(cfg["vocab_merges"]) or not (0 <= cfg["vocab_merges"] <= 2000):
        fail("vocab_merges は 0 から 2000 の整数で指定してください（0 はバイト語彙）")
    if cfg["method"] not in METHODS:
        fail("method は adamw か sgd を指定してください")
    for key in ("d_model", "n_layer", "n_head", "context", "steps", "batch_size", "log_every"):
        if not is_int(cfg[key]) or cfg[key] < 1:
            fail(f"{key} は 1 以上の整数で指定してください")
    if not is_int(cfg["seed"]) or not (0 <= cfg["seed"] <= MAX_SEED):
        fail(f"seed は 0 から {MAX_SEED} までの整数で指定してください")
    if cfg["context"] > 1024:
        fail("context は 1024 以下にしてください")
    if cfg["steps"] > 1000000:
        fail("steps は 1000000 以下にしてください")
    if cfg["arch"] in ("transformer", "llama", "hybrid", "moe") and cfg["d_model"] % cfg["n_head"] != 0:
        fail("d_model は n_head で割り切れる値にしてください")
    if "n_kv_head" in cfg:
        kv = cfg["n_kv_head"]
        if cfg["arch"] not in ("llama", "hybrid", "moe"):
            fail("n_kv_head は arch が llama か hybrid の時だけ指定できます")
        if not is_int(kv) or kv < 1 or cfg["n_head"] % kv != 0:
            fail("n_kv_head は 1 以上で、n_head を割り切る整数にしてください（Q の頭数が K・V の整数倍である必要があります）")
    if not is_number(cfg["lr"]) or not (0.0 < cfg["lr"] < 1.0):
        fail("lr は 0 より大きく 1 未満の数にしてください")
    if not is_number(cfg["valid_fraction"]) or not (0.0 <= cfg["valid_fraction"] < 0.5):
        fail("valid_fraction は 0 以上 0.5 未満にしてください")
    if not is_int(cfg["patience"]) or cfg["patience"] < 0:
        fail("patience は 0 以上の整数で指定してください（0 は早期終了しない）")
    if not is_int(cfg["eval_every"]) or cfg["eval_every"] < 1:
        fail("eval_every は 1 以上の整数で指定してください")
    if not is_int(cfg["checkpoint_every"]) or cfg["checkpoint_every"] < 0:
        fail("checkpoint_every は 0 以上の整数で指定してください（0 は保存しない）")
    if not is_int(cfg["checkpoint_keep_last"]) or cfg["checkpoint_keep_last"] < 1:
        fail("checkpoint_keep_last は 1 以上の整数で指定してください（0 は無制限ではなく拒否します）")
    # 保存計画の上限（0 は上限なし）。真偽値は整数として受け付けない
    for key, label in (("checkpoint_max_count", "件数"), ("checkpoint_max_total_bytes", "合計バイト")):
        if isinstance(cfg[key], bool) or not is_int(cfg[key]) or cfg[key] < 0:
            fail(f"{key} は 0 以上の整数で指定してください（0 は{label}の上限なし）")
    if not isinstance(cfg["checkpoint_retention_apply"], bool):
        fail("checkpoint_retention_apply は真偽で指定してください（偽は削除せず計画だけを報告します）")
    for key in ("checkpoint_max_bytes", "checkpoint_min_free_bytes"):
        if not is_int(cfg[key]) or cfg[key] < 0:
            fail(f"{key} は 0 以上の整数で指定してください（0 は検査しない）")
    if not isinstance(cfg["checkpoint_keep_best"], bool):
        fail("checkpoint_keep_best は真偽で指定してください")
    _check_checkpoint_limits(req)  # 明示された上限（U3303）。省略は従来どおり上限なし
    _check_gate_keys(cfg)  # 時間帯の判定と plan_keep の上限（U3801・U3806）。省略は従来どおり
    if not is_int(cfg["lora_rank"]) or not (0 <= cfg["lora_rank"] <= cfg["d_model"]):
        fail("lora_rank は 0（LoRA を使わない）から d_model までの整数で指定してください")
    if cfg["lora_target"] not in ("head", "all"):
        fail("lora_target は head（出力層だけ）か all（出力層と各層の全結合）で指定してください")
    if cfg["lora_target"] == "all" and cfg["arch"] not in ("transformer", "llama"):
        fail("lora_target が all は transformer と llama だけで使えます（lstm と gru は head だけ）")
    if cfg["arch"] in ("llama", "hybrid", "moe") and (cfg["d_model"] // cfg["n_head"]) % 2 != 0:
        fail("llama と hybrid は頭の次元（d_model ÷ n_head）が偶数である必要があります（RoPE のため）")
    if not isinstance(cfg["resume"], bool):
        fail("resume は true か false で指定してください")
    # 学習規則（U459）。weight_decay の None は手法ごとの従来値を使う
    wd = cfg["weight_decay"]
    if wd is not None and (not is_number(wd) or not math.isfinite(float(wd)) or not (0.0 <= wd <= 1.0)):
        fail("weight_decay は 0 以上 1 以下の数で指定してください（省略時は adamw が 0.01、sgd が 0）")
    gc = cfg["grad_clip"]
    if not is_number(gc) or not math.isfinite(float(gc)) or gc < 0:
        fail("grad_clip は 0 以上の有限な数で指定してください（0 は切り詰めない）")
    ls = cfg["label_smoothing"]
    if not is_number(ls) or not math.isfinite(float(ls)) or not (0.0 <= ls < 1.0):
        fail("label_smoothing は 0 以上 1 未満の数で指定してください")
    if cfg["device"] not in ("auto", "cpu", "cuda"):
        fail("device は auto、cpu、cuda のどれかにしてください")
    return cfg


# {"責務":{"pick_device":"使う計算装置を決める（auto は GPU があれば cuda、無ければ cpu）"},
#  "引数":{"name":"指定（auto・cpu・cuda）"},"戻り値":{"device":"torch.device"}}
def pick_device(name):
    if name not in ("auto", "cpu", "cuda"):
        fail("device は auto、cpu、cuda のどれかにしてください")
    if name == "cpu":
        return torch.device("cpu")
    if name == "cuda":
        if not torch.cuda.is_available():
            fail("cuda が指定されましたが、GPU から使えません")
        return torch.device("cuda")
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


# {"責務":{"load_tokens":"テキストのファイルを読み、バイト列を語彙の番号の列にする"},
#  "引数":{"path":"UTF-8 のテキストファイル"},"戻り値":{"tokens":"語彙の番号（long）の1次元テンソル"}}
def dataset_listing(path):
    # {"責務":{"dataset_listing":"フォルダのデータに使った .txt の一覧（相対パスと大きさ）を返す。ファイルの指定なら空の一覧"},
    #  "処理":["フォルダなら read_dataset_bytes と同じ規則で .txt を集める","相対パスと大きさを昇順に並べる"],
    #  "引数":{"path":"データのファイルまたはフォルダ"},"戻り値":{"files":"[{path, bytes}] の並び（ファイル指定なら空）"},
    #  "副作用":{"ファイル":"読むだけ"}}
    if not os.path.isdir(path):
        return []
    files = []
    for root, _dirs, names in os.walk(path):
        for name in names:
            if textinput.accepted_kind(name):
                full = os.path.join(root, name)
                rel = os.path.relpath(full, path).replace(os.sep, "/")
                files.append({"path": rel, "bytes": os.path.getsize(full)})
    return sorted(files, key=lambda f: f["path"])


# {"責務":{"dataset_kinds":"学習データの種類の絞り込みを、要求から読む（省略時は全部）。text・markdown・code・subtitle・table のどれかだけを許す"},
#  "引数":{"req":"学習・評価の入力（dataset_kinds を見る）"},
#  "戻り値":"種類の集合（set）、または None（絞り込み無し）",
#  "エラー":"種類が配列でない・知らない種類を含む時は INVALID_INPUT"}
def dataset_kinds(req):
    kinds = req.get("dataset_kinds")
    if kinds is None:
        return None
    allowed = {"text", "markdown", "code", "subtitle", "table"}
    if not isinstance(kinds, list) or not kinds or not all(isinstance(k, str) and k in allowed for k in kinds):
        fail("dataset_kinds は text・markdown・code・subtitle・table から選んだ、1 つ以上の配列にしてください")
    return set(kinds)


# {"責務":{"read_files_parallel":"複数ファイルのバイト列を、スレッドで並列に読む（I/O のみ。検査や変換はしない）"},
#  "処理":["並列数は workers、省略時は min(8, ファイル数)","ThreadPoolExecutor.map で、入力のファイル順のまま結果を返す"],
#  "引数":{"paths":"ファイルのパスの列","workers":"並列数（None で既定、1 以上）"},
#  "戻り値":"入力と同じ順のバイト列のリスト","副作用":"ファイルを読む",
#  "エラー":"読めないファイルの OSError はそのまま送出（先頭側の失敗が先に出る）"}
def read_files_parallel(paths, workers=None):
    paths = list(paths)
    if not paths:
        return []
    n = min(8, len(paths)) if workers is None else max(1, min(int(workers), len(paths)))

    def _read(p):
        with open(p, "rb") as f:
            return f.read()

    if n == 1:
        return [_read(p) for p in paths]
    with concurrent.futures.ThreadPoolExecutor(max_workers=n) as ex:
        return list(ex.map(_read, paths))


def read_dataset_bytes(path, kinds=None, workers=None):
    # {"責務":{"read_dataset_bytes":"学習・評価のデータを、一つのファイルかフォルダ（中の .txt を相対パスの順に連結）から読む"},
    #  "処理":["フォルダなら中の .txt を再帰的に集め、相対パスの昇順に並べる","各ファイルの内容を、区切りの改行を挟んで連結する","ファイルなら中身をそのまま読む"],
    #  "引数":{"path":"データのファイルまたはフォルダ","kinds":"種類の絞り込み","workers":"読み込みの並列数（省略時は min(8, ファイル数)）"},"戻り値":{"raw":"バイト列"},
    #  "エラー":"無い・空・.txt の無いフォルダは fail（入力の誤り）"}
    # 無いファイルは利用者が直せる入力の誤りなので、PyTorch の例外（TRAIN_FAILED）にせず入力の誤りとして返す
    if os.path.isdir(path):
        names = []
        for root, _dirs, files in os.walk(path):
            for name in files:
                kind = textinput.accepted_kind(name)
                # PDF は学習フォルダでは text として絞り込む（U1604）
                if kind and (kinds is None or textinput.folder_kind(kind) in kinds):
                    names.append(os.path.relpath(os.path.join(root, name), path))
        if not names:
            fail(f"フォルダに学習に使えるファイル（.txt・.md・主なコード）がありません: {path}")
        parts = []
        ordered = sorted(names, key=lambda r: r.replace(os.sep, "/"))
        # 読み込み（I/O）だけを並列にする。map は入力の順に結果を返すので、連結の順は変わらない
        for rel, raw in zip(ordered, read_files_parallel([os.path.join(path, r) for r in ordered], workers)):
            try:
                parts.append(textinput.normalize(raw, textinput.accepted_kind(rel)))
            except UnicodeDecodeError:
                fail(f"UTF-8 でないファイルがあります: {rel}")
            except ValueError:
                fail(f"読めないファイルがあります（壊れた .xlsx など）: {rel}")
        raw = b"\n".join(parts)
    elif os.path.isfile(path):
        with open(path, "rb") as f:
            raw = f.read()
    else:
        fail(f"データのファイルが見つかりません: {path}")
    if not raw:
        fail("学習データが空です")
    return raw


def load_tokens(path, kinds=None, workers=None):
    # {"責務":{"load_tokens":"学習・評価のデータを、バイトの ID（0〜255）の列にする"},"引数":{"path":"ファイルまたはフォルダ","kinds":"種類の絞り込み","workers":"読込みの並列数（None で既定）"},"戻り値":{"tokens":"long のテンソル"},"エラー":"read_dataset_bytes と同じ"}
    raw = read_dataset_bytes(path, kinds, workers)
    return torch.tensor(list(raw), dtype=torch.long)


# {"責務":{"is_letter":"文字が文字（Unicode の L）か","is_number":"文字が数字（Unicode の N）か"},
#  "引数":{"c":"一文字"},"戻り値":{"ok":"真偽"}}
def is_unicode_letter(c):
    return unicodedata.category(c).startswith("L")


def is_unicode_number(c):
    return unicodedata.category(c).startswith("N")


# {"責務":{"pre_split_chars":"GPT-2 形式の前処理の区切りで、文字列を部分文字列の列にする（llama.cpp の既定の BPE と同じ区切り）"},
#  "処理":["各位置で、縮約・語・数・記号・空白の順に、先頭から一致する規則を使う","空白の扱いは \\s+(?!\\S) と \\s+ に従い、最後の空白は次の語へ残す"],
#  "引数":{"text":"文字列"},"戻り値":{"parts":"部分文字列の列（list of str）"}}
def pre_split_chars(text):
    parts, i, n = [], 0, len(text)
    contractions = ("'s", "'t", "'re", "'ve", "'m", "'ll", "'d")
    while i < n:
        c = text[i]
        hit = next((k for k in contractions if text.startswith(k, i)), None)
        if hit:
            j = i + len(hit)
        else:
            lead = 1 if c == " " and i + 1 < n else 0
            nxt = text[i + lead] if i + lead < n else ""
            if nxt and is_unicode_letter(nxt):
                j = i + lead
                while j < n and is_unicode_letter(text[j]):
                    j += 1
            elif nxt and is_unicode_number(nxt):
                j = i + lead
                while j < n and is_unicode_number(text[j]):
                    j += 1
            elif nxt and not nxt.isspace():
                j = i + lead
                while j < n and not text[j].isspace() and not is_unicode_letter(text[j]) and not is_unicode_number(text[j]):
                    j += 1
            else:
                # 空白の並び: 次が空白でない語なら、最後の一つを次の語へ残す（\s+(?!\S)）
                j = i
                while j < n and text[j].isspace():
                    j += 1
                if j < n and j - i > 1:
                    j -= 1
        parts.append(text[i:j])
        i = j
    return parts


# {"責務":{"pre_chunks":"バイトの列を、前処理の区切りごとのバイトの列にする（不正な UTF-8 は元のバイトのまま残す）"},
#  "処理":["バイトを surrogateescape で文字列にし、区切りごとに戻してバイトの列にする"],
#  "引数":{"raw":"バイトの列（list of int）","pre":"前処理の名前（gpt2 か none）"},"戻り値":{"chunks":"区切りごとのバイトの列（list of list of int）"}}
def pre_chunks(raw, pre):
    if pre == "none":
        return [list(raw)]
    text = bytes(raw).decode("utf-8", errors="surrogateescape")
    return [list(part.encode("utf-8", errors="surrogateescape")) for part in pre_split_chars(text)]


# {"責務":{"learn_merges":"学習データのバイト列から、頻度の高い隣り合う対を順に統合する規則を決める（BPE）"},
#  "処理":["先頭の最大 200,000 バイトを使う","最も多い対を、同数なら番号の小さい対を選び、新しい番号（256 以降）に統合する","2 回未満しか出ない対で止める"],
#  "引数":{"raw":"学習用のバイトの列（list of int）","n":"統合の数"},"戻り値":{"merges":"統合の規則（[a, b] の列。i 番目は 256+i の番号になる）"}}
def learn_merges(raw, n, pre="gpt2"):
    # 対の数えは一度だけ行い、統合で変わった区切りだけ差し引いて足す（結果は毎回数え直す方法と同じ）
    chunks = pre_chunks(list(raw[:BPE_SAMPLE_BYTES]), pre)
    counts = Counter()
    for seq in chunks:
        counts.update(zip(seq, seq[1:]))
    merges = []
    for i in range(n):
        if not counts:
            break
        pair, count = max(counts.items(), key=lambda kv: (kv[1], -kv[0][0], -kv[0][1]))
        if count < 2:
            break
        merges.append([pair[0], pair[1]])
        new = VOCAB + i
        for k, seq in enumerate(chunks):
            if pair not in zip(seq, seq[1:]):
                continue
            merged = merge_pair(seq, pair, new)
            for old_pair in zip(seq, seq[1:]):
                counts[old_pair] -= 1
                if counts[old_pair] == 0:
                    del counts[old_pair]
            for new_pair in zip(merged, merged[1:]):
                counts[new_pair] += 1
            chunks[k] = merged
    return merges


# {"責務":{"merge_pair":"列の中の対を、一つの番号に置き換える"},
#  "処理":["左から見て、対と一致したら二つを新しい番号一つにする"],
#  "引数":{"seq":"番号の列","pair":"置き換える対（a, b）","new":"新しい番号"},"戻り値":{"seq":"置き換えた列（list of int）"}}
def merge_pair(seq, pair, new):
    out, i = [], 0
    while i < len(seq):
        if i + 1 < len(seq) and seq[i] == pair[0] and seq[i + 1] == pair[1]:
            out.append(new)
            i += 2
        else:
            out.append(seq[i])
            i += 1
    return out


# {"責務":{"encode_bpe":"バイト列を、統合の規則で語彙の番号の列にする"},
#  "処理":["バイトの番号の列から始め、規則を順に適用する"],
#  "引数":{"raw":"バイトの列（long のテンソル）","merges":"統合の規則"},"戻り値":{"tokens":"語彙の番号（long）の1次元テンソル"}}
def encode_bpe(raw, merges, pre="none"):
    out = []
    for seq in pre_chunks(raw.tolist(), pre):
        # 連結リストと索引で統合する高速版（結果は規則の順に当てた逐次の結果と同じ）
        out += bpe_fast.encode_seq_fast(seq, [(pair[0], pair[1]) for pair in merges])
    return torch.tensor(out, dtype=torch.long)


# {"責務":{"decode_bpe":"語彙の番号の列を、元のバイト列に戻す"},
#  "処理":["各番号の中身（バイト列）を、統合の規則の順に作る","番号の列を並べてバイト列にする"],
#  "引数":{"ids":"語彙の番号の列","merges":"統合の規則"},"戻り値":{"raw":"バイト列（bytes）"}}
def decode_bpe(ids, merges):
    table = [bytes([i]) for i in range(VOCAB)]
    for pair in merges:
        table.append(table[pair[0]] + table[pair[1]])
    return b"".join(table[i] for i in ids)


# {"責務":{"load_merges":"成果物の統合の規則を読む（バイト語彙なら空）"},
#  "処理":["統合の数が 0 なら空を返す","tokenizer.json を読み、統合の数と合うか確かめる"],
#  "引数":{"model_dir":"成果物のフォルダ","cfg":"config.json の設定"},"戻り値":{"merges":"統合の規則の list"},
#  "エラー":"tokenizer.json が無い・読めない・形式や規則の形が合わない時は INVALID_INPUT"}
def load_merges(model_dir, cfg, ids_ok=False):
    if cfg.get("tokenizer") == "ids" and not ids_ok:  # HF の語彙を ID のまま持つ成果物は、文字列の入出力に使えない（U283）
        fail("この成果物はトークン ID 専用です（tokenizer が ids）。文字列の入出力には使えません")
    if cfg.get("tokenizer") == "ids":  # ID の入出力（U305）。統合の規則は持たない
        return []
    n = cfg.get("vocab_merges", 0)
    if n == 0:
        return []
    path = os.path.join(model_dir, "tokenizer.json")
    if not os.path.isfile(path):
        fail("成果物のフォルダに tokenizer.json がありません（BPE の成果物には必要です）")
    try:
        with open(path, encoding="utf-8") as f:
            tok = json.load(f)
    except ValueError:
        fail("tokenizer.json が JSON として読めません")
    if not isinstance(tok, dict) or tok.get("format") != "open-llm-learner.tokenizer" or tok.get("format_version") != 1 \
            or tok.get("type") != "bpe":
        fail("tokenizer.json の形式が、この MOD の統合の規則と違います")
    merges = tok.get("merges")
    if not isinstance(merges, list) or len(merges) != n:
        fail("tokenizer.json の統合の数が config.json と合いません")
    # 各規則は、それより前に作られた番号（バイトか、先の統合）だけを使える
    for i, pair in enumerate(merges):
        if not (isinstance(pair, list) and len(pair) == 2 and all(is_int(v) and 0 <= v < VOCAB + i for v in pair)):
            fail("tokenizer.json の統合の規則が壊れています")
    return [list(pair) for pair in merges]


# {"責務":{"split":"語彙の列を学習用と検証用に分ける"},
#  "引数":{"tokens":"語彙の列","valid_fraction":"検証用の割合"},"戻り値":{"train":"学習用","valid":"検証用"}}
def split(tokens, valid_fraction, context):
    n_valid = int(len(tokens) * valid_fraction)
    train, valid = tokens[: len(tokens) - n_valid], tokens[len(tokens) - n_valid :]
    if len(train) <= context + 1:
        fail("学習データが短すぎます（context より長いデータにしてください）")
    return train, valid


# {"責務":{"TransformerLM":"decoder-only の Transformer の言語モデル（因果マスク付き）"},
#  "フィールド":{"tok":"語彙の埋め込み","pos":"位置の埋め込み","blocks":"Transformer の層","head":"次の語彙の予測"}}
# {"責務":{"AttnBlock":"前層正規化の Transformer の一層（因果的な自己注意と、ゲルの全結合）を作る。注意の射影を独立の線形層にし、LoRA を当てられるようにする"},
#  "引数":{"d":"埋め込みの次元","heads":"注意の頭の数（d で割り切れること）"},
#  "フィールド":{"ln1":"注意の前の正規化","qkv":"問い・鍵・値を一度に作る線形層","proj":"注意の出力の線形層","ln2":"全結合の前の正規化","linear1":"d から 4d への全結合","linear2":"4d から d への全結合"},
#  "補足":["旧構造（nn.TransformerEncoderLayer）と同じ計算。旧の成果物は remap_legacy_state で読み替える"]}
class AttnBlock(nn.Module):
    # {"責務":{"__init__":"層の部品を作る"},"引数":{"d":"埋め込みの次元","heads":"注意の頭の数"}}
    def __init__(self, d, heads):
        super().__init__()
        self.heads = heads
        self.ln1 = nn.LayerNorm(d)
        self.qkv = nn.Linear(d, 3 * d)
        self.proj = nn.Linear(d, d)
        self.ln2 = nn.LayerNorm(d)
        self.linear1 = nn.Linear(d, 4 * d)
        self.linear2 = nn.Linear(4 * d, d)

    # {"責務":{"forward":"因果的な自己注意と全結合を通し、同じ形の出力を返す"},"引数":{"x":"（batch, T, d）"},"戻り値":{"y":"（batch, T, d）"}}
    def forward(self, x):
        b, t, d = x.shape
        q, k, v = self.qkv(self.ln1(x)).split(d, dim=-1)
        hd = d // self.heads

        def heads_first(z):
            # 頭ごとに分けた（batch, 頭, T, hd）の形にする
            return z.view(b, t, self.heads, hd).transpose(1, 2)

        a = F.scaled_dot_product_attention(heads_first(q), heads_first(k), heads_first(v), is_causal=True)
        x = x + self.proj(a.transpose(1, 2).reshape(b, t, d))
        return x + self.linear2(F.gelu(self.linear1(self.ln2(x))))

    # {"責務":{"step":"新しい一つの位置を、過去の鍵と値（キャッシュ）を使って計算する（推論の高速化）"},
    #  "処理":["新しい位置の問い・鍵・値を作り、キャッシュの鍵と値の後ろに足す","問いは過去全部を見てよいので、因果のマスクは使わない","全結合を通し、新しいキャッシュを返す"],
    #  "引数":{"x":"新しい位置の表現（batch, 1, d）","kv":"過去の（鍵, 値）。最初は None"},
    #  "戻り値":"（新しい表現, 新しい（鍵, 値））",
    #  "補足":["forward の一位置ずつの結果と同じ値になる（試験で確かめる）"]}
    def step(self, x, kv=None):
        b, t, d = x.shape
        q, k, v = self.qkv(self.ln1(x)).split(d, dim=-1)
        hd = d // self.heads

        def heads_first(z):
            return z.view(b, t, self.heads, hd).transpose(1, 2)

        q, k, v = heads_first(q), heads_first(k), heads_first(v)
        if kv is not None:
            k = torch.cat([kv[0], k], dim=2)
            v = torch.cat([kv[1], v], dim=2)
        a = F.scaled_dot_product_attention(q, k, v, is_causal=False)
        x = x + self.proj(a.transpose(1, 2).reshape(b, t, d))
        return x + self.linear2(F.gelu(self.linear1(self.ln2(x)))), (k, v)


class TransformerLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みの次元","layers":"層の数","heads":"注意の頭の数","ctx":"最大の文脈長"}}
    def __init__(self, d, layers, heads, ctx, vocab=VOCAB):
        super().__init__()
        self.tok = nn.Embedding(vocab, d)
        self.pos = nn.Embedding(ctx, d)
        self.blocks = nn.ModuleList([AttnBlock(d, heads) for _ in range(layers)])
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)
        self.grad_checkpoint = False  # True の時、学習中は各層の途中結果を保存せず逆伝播で計算し直す

    # {"責務":{"tie_weights":"出力層の重みを埋め込みの重みと同じ実体にする（重みの共有）"},"処理":"head.weight を tok.weight に差し替える。形は同じ（語彙 × 次元）。"}
    def tie_weights(self):
        self.head.weight = self.tok.weight

    # {"責務":{"lora_linears":"LoRA の対象（全結合）を、親の層と属性の組で挙げる"},"戻り値":{"items":"（親, 属性名）の列"},"補足":["注意の射影（qkv・proj）と全結合（linear1・linear2）を挙げる"]}
    def lora_linears(self):
        items = []
        for blk in self.blocks:
            items += [(blk, "qkv"), (blk, "proj"), (blk, "linear1"), (blk, "linear2")]
        return items

    # {"責務":{"forward":"語彙の列から、各位置の次の語彙の予測（ロジット）を出す"},"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, VOCAB）"}}
    def forward(self, x):
        t = x.size(1)
        h = self.tok(x) + self.pos(torch.arange(t, device=x.device))
        for blk in self.blocks:
            if self.grad_checkpoint and self.training and torch.is_grad_enabled():
                h = torch.utils.checkpoint.checkpoint(blk, h, use_reentrant=False)  # 途中結果を捨て、逆伝播で再計算する
            else:
                h = blk(h)
        return self.head(self.norm(h))

    # {"責務":{"step":"一つの新しい語彙を、キャッシュを使って次の語彙の予測（最後の位置のロジット）にする（推論の高速化）"},
    #  "処理":["位置の埋め込みを、今の位置の番号で作る","各層の step にキャッシュを渡し、新しいキャッシュを集める","最後の位置のロジットを返す"],
    #  "引数":{"x":"語彙の番号（batch, 1）","pos":"今の位置の番号（文脈の長さ未満）","caches":"層ごとの（鍵, 値）のリスト。最初は None の並び"},
    #  "戻り値":"（ロジット（batch, 語彙）, 新しいキャッシュのリスト）",
    #  "補足":["キャッシュの長さが文脈の長さに達したら、呼び出し側が作り直す"]}
    def step(self, x, pos, caches):
        h = self.tok(x) + self.pos(torch.tensor([pos], device=x.device))
        new = []
        for blk, kv in zip(self.blocks, caches):
            h, kv2 = blk.step(h, kv)
            new.append(kv2)
        return self.head(self.norm(h))[:, -1], new


# {"責務":{"remap_legacy_state":"旧構造（nn.TransformerEncoder）の重みの名前を、今の構造の名前に読み替える。旧の成果物を読めるようにするため"},
#  "処理":["旧の名前（blocks.layers.N.self_attn.in_proj_* など）を、今の名前（blocks.N.qkv など）へ写す","旧の名前が無い重みは、そのまま残す"],
#  "引数":{"state":"読み込んだ state_dict"},"戻り値":{"state":"今の構造の名前の state_dict（旧の名前が無ければ同じ物）"}}
def remap_legacy_state(state):
    if not any(".self_attn." in k or k.startswith("blocks.layers.") for k in state):
        return state
    names = {"self_attn.in_proj_weight": "qkv.weight", "self_attn.in_proj_bias": "qkv.bias",
             "self_attn.out_proj.weight": "proj.weight", "self_attn.out_proj.bias": "proj.bias",
             "norm1.weight": "ln1.weight", "norm1.bias": "ln1.bias",
             "norm2.weight": "ln2.weight", "norm2.bias": "ln2.bias"}
    out = {}
    for key, value in state.items():
        m = re.match(r"blocks\.layers\.(\d+)\.(.*)$", key)
        if m:
            out[f"blocks.{m.group(1)}." + names.get(m.group(2), m.group(2))] = value
        else:
            out[key] = value
    return out


# {"責務":{"RMSNorm":"二乗平均の平方根で割る正規化（Llama 系の層の正規化。平均を引かず、重みだけを持つ）"},
#  "フィールド":{"weight":"各次元の倍率（初めは 1）","eps":"0 割りを避ける小さな値"}}
class RMSNorm(nn.Module):
    # {"責務":{"__init__":"倍率を作る"},"引数":{"d":"次元","eps":"小さな値"}}
    def __init__(self, d, eps=1e-5):
        super().__init__()
        self.weight = nn.Parameter(torch.ones(d))
        self.eps = eps

    # {"責務":{"forward":"最後の次元を二乗平均の平方根で割り、倍率をかける"},"引数":{"x":"入力"},"戻り値":{"y":"正規化した出力"}}
    def forward(self, x):
        return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + self.eps) * self.weight


# {"責務":{"rope_angles":"RoPE の回転の cos と sin を、位置と頭の次元から作る（llama.cpp の normal 形式：隣り合う二つずつを組む）"},
#  "引数":{"t":"系列の長さ","hd":"頭の次元（偶数）","device":"置く場所"},"戻り値":{"cos":"（T, hd/2）","sin":"（T, hd/2）"}}
def rope_angles(t, hd, device):
    inv = 1.0 / (10000.0 ** (torch.arange(0, hd, 2, dtype=torch.float32, device=device) / hd))
    ang = torch.arange(t, dtype=torch.float32, device=device)[:, None] * inv[None, :]
    return torch.cos(ang), torch.sin(ang)


# {"責務":{"apply_rope":"頭ごとの q・k に RoPE を当てる（隣り合う二つの成分を回す）"},
#  "引数":{"x":"（B, H, T, hd）","cos":"（T, hd/2）","sin":"（T, hd/2）"},"戻り値":{"y":"同じ形の回した値"}}
def apply_rope(x, cos, sin):
    x2 = x.reshape(*x.shape[:-1], -1, 2)
    x0, x1 = x2[..., 0], x2[..., 1]
    y0 = x0 * cos - x1 * sin
    y1 = x0 * sin + x1 * cos
    return torch.stack((y0, y1), dim=-1).flatten(-2)


# {"責務":{"LlamaBlock":"Llama 系の一層（RMSNorm・RoPE つきの注意・SwiGLU の全結合）。名前は GGUF の名前と対応させる"}}
class LlamaBlock(nn.Module):
    # {"責務":{"__init__":"層を作る。K・V の頭数を Q と分けて持てる（GQA。U470）"},
    #  "引数":{"d":"次元","heads":"Q の頭の数","kv_heads":"K・V の頭の数（None は heads と同じ＝従来の多頭注意）"},
    #  "エラー":{"InputError":"kv_heads が 1 未満、または heads を割り切らない時"}}
    def __init__(self, d, heads, kv_heads=None):
        super().__init__()
        kv_heads = heads if kv_heads is None else kv_heads
        if not isinstance(kv_heads, int) or isinstance(kv_heads, bool) or kv_heads < 1 or heads % kv_heads != 0:
            fail("K・V の頭数は 1 以上で、Q の頭数を割り切る整数にしてください")
        self.heads = heads
        self.kv_heads = kv_heads
        self.attn_norm = RMSNorm(d)
        kv_dim = kv_heads * (d // heads)  # K・V の出力次元（頭の次元 × KV の頭数）
        self.q = nn.Linear(d, d, bias=False)
        self.k = nn.Linear(d, kv_dim, bias=False)
        self.v = nn.Linear(d, kv_dim, bias=False)
        self.o = nn.Linear(d, d, bias=False)
        self.ffn_norm = RMSNorm(d)
        self.gate = nn.Linear(d, 4 * d, bias=False)
        self.up = nn.Linear(d, 4 * d, bias=False)
        self.down = nn.Linear(4 * d, d, bias=False)

    # {"責務":{"forward":"一層を通す（因果の注意と全結合の残差つき。K・V が少ない時は、各 KV 頭を繰り返して Q の頭数に合わせる）"},"引数":{"h":"（B, T, d）","cos":"RoPE の cos","sin":"RoPE の sin"},"戻り値":{"h":"（B, T, d）"}}
    def forward(self, h, cos, sin):
        b, t, d = h.shape
        hd = d // self.heads
        a = self.attn_norm(h)
        def heads_of(lin, n):
            return lin(a).view(b, t, n, hd).transpose(1, 2)
        q = apply_rope(heads_of(self.q, self.heads), cos, sin)
        k = apply_rope(heads_of(self.k, self.kv_heads), cos, sin)
        v = heads_of(self.v, self.kv_heads)
        if self.kv_heads != self.heads:  # GQA: 各 KV 頭を group 回ずつ並べる（HF の repeat_kv と同じ並び）
            group = self.heads // self.kv_heads
            k, v = k.repeat_interleave(group, dim=1), v.repeat_interleave(group, dim=1)
        att = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        h = h + self.o(att.transpose(1, 2).reshape(b, t, d))
        f = self.ffn_norm(h)
        return h + self.down(F.silu(self.gate(f)) * self.up(f))

    # {"責務":{"step":"新しい一つの位置を、過去の鍵と値（RoPE 適用済み・KV の頭数のまま）のキャッシュを使って計算する（U270 の拡張）"},
    #  "処理":["新しい位置の q・k に、その位置の RoPE を当てる","k・v をキャッシュの後ろに足す","GQA なら繰り返して Q の頭数に合わせ、因果のマスクなしで注意を取る","全結合を通し、新しいキャッシュを返す"],
    #  "引数":{"h":"新しい位置の表現（B, 1, d）","cos":"その位置の RoPE の cos（1, hd/2）","sin":"同 sin","kv":"過去の（鍵, 値）。最初は None"},
    #  "戻り値":"（新しい表現, 新しい（鍵, 値））","補足":["forward の一位置ずつの結果と同じ値になる（試験で確かめる）"]}
    def step(self, h, cos, sin, kv=None):
        b, t, d = h.shape
        hd = d // self.heads
        a = self.attn_norm(h)
        def heads_of(lin, n):
            return lin(a).view(b, t, n, hd).transpose(1, 2)
        q = apply_rope(heads_of(self.q, self.heads), cos, sin)
        k = apply_rope(heads_of(self.k, self.kv_heads), cos, sin)
        v = heads_of(self.v, self.kv_heads)
        if kv is not None:
            k, v = torch.cat([kv[0], k], dim=2), torch.cat([kv[1], v], dim=2)
        new = (k, v)  # キャッシュは繰り返す前（KV の頭数）で持つ
        if self.kv_heads != self.heads:
            group = self.heads // self.kv_heads
            k, v = k.repeat_interleave(group, dim=1), v.repeat_interleave(group, dim=1)
        att = F.scaled_dot_product_attention(q, k, v, is_causal=False)
        h = h + self.o(att.transpose(1, 2).reshape(b, t, d))
        f = self.ffn_norm(h)
        return h + self.down(F.silu(self.gate(f)) * self.up(f)), new


# {"責務":{"LlamaLM":"Llama 系の言語モデル（RMSNorm・RoPE・SwiGLU。GGUF の llama の構造と同じ名前と規則で、llama.cpp で読める）"}}
class LlamaLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"次元","layers":"層の数","heads":"頭の数","vocab":"語彙の数","kv_heads":"K・V の頭の数（None は heads と同じ）"}}
    def __init__(self, d, layers, heads, vocab=VOCAB, kv_heads=None):
        super().__init__()
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(LlamaBlock(d, heads, kv_heads) for _ in range(layers))
        self.norm = RMSNorm(d)
        self.head = nn.Linear(d, vocab, bias=False)

    # {"責務":{"lora_linears":"LoRA の対象（全結合）を、親の層と属性の組で挙げる（注意の四つの線形層と全結合の三つ）"},"戻り値":{"items":"（親, 属性名）の列"}}
    def lora_linears(self):
        items = []
        for blk in self.blocks:
            items += [(blk, n) for n in ("q", "k", "v", "o", "gate", "up", "down")]
        return items

    # {"責務":{"forward":"語彙の列から、各位置の次の語彙の予測（ロジット）を出す"},"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"}}
    def forward(self, x):
        b, t = x.shape
        h = self.tok(x)
        cos, sin = rope_angles(t, h.shape[-1] // self.blocks[0].heads, x.device)
        for blk in self.blocks:
            h = blk(h, cos, sin)
        return self.head(self.norm(h))

    # {"責務":{"step":"一つの新しい語彙を、キャッシュを使って最後の位置のロジットにする（U270 の拡張）"},
    #  "引数":{"x":"語彙の番号（batch, 1）","pos":"今の位置の番号","caches":"層ごとの（鍵, 値）。最初は None の並び"},
    #  "戻り値":"（ロジット（batch, 語彙）, 新しいキャッシュのリスト）"}
    def step(self, x, pos, caches):
        h = self.tok(x)
        cos, sin = rope_angles(pos + 1, h.shape[-1] // self.blocks[0].heads, x.device)
        cos, sin = cos[pos:pos + 1], sin[pos:pos + 1]  # 今の位置の行だけ使う
        new = []
        for blk, kv in zip(self.blocks, caches):
            h, kv2 = blk.step(h, cos, sin, kv)
            new.append(kv2)
        return self.head(self.norm(h))[:, -1], new


# {"責務":{"StateBlock":"線形状態の一層（対角の線形再帰 h_t = a ⊙ h_{t-1} + u_t と、SwiGLU の全結合。どちらも RMSNorm の前置・残差つき。U463）"},
#  "フィールド":{"norm":"再帰の前の正規化","inp":"入力の射影","gate":"出力のゲート","out":"再帰の出力の射影","decay_raw":"減衰（sigmoid で 0〜1 の a になる、次元ごとの学習値）",
#    "ffn_norm":"全結合の前の正規化","ffn_gate/ffn_up/ffn_down":"SwiGLU の全結合"}}
class StateBlock(nn.Module):
    # {"責務":{"__init__":"層の部品を作る"},"引数":{"d":"次元"}}
    def __init__(self, d):
        super().__init__()
        self.norm = RMSNorm(d)
        self.inp = nn.Linear(d, d, bias=False)
        self.gate = nn.Linear(d, d, bias=False)
        self.out = nn.Linear(d, d, bias=False)
        self.decay_raw = nn.Parameter(torch.full((d,), 2.0))  # sigmoid(2) ≒ 0.88。初めは長めに覚える
        self.ffn_norm = RMSNorm(d)
        self.ffn_gate = nn.Linear(d, 4 * d, bias=False)
        self.ffn_up = nn.Linear(d, 4 * d, bias=False)
        self.ffn_down = nn.Linear(4 * d, d, bias=False)

    # {"責務":{"forward":"線形再帰（時間順に状態を更新）と全結合を残差つきで通す"},
    #  "処理":["正規化した入力を射影し、時刻ごとに h = a*h + u で状態を更新する","状態をゲートで絞って射影し、残差に足す","全結合を通す"],
    #  "引数":{"h":"（B, T, d）"},"戻り値":{"h":"（B, T, d）"},"補足":["未来の時刻を見ない（因果的）。位置の情報は状態の減衰が担う"]}
    def forward(self, h):
        a = self.norm(h)
        u = self.inp(a)
        decay = torch.sigmoid(self.decay_raw)
        state = torch.zeros_like(u[:, 0])
        outs = []
        for t in range(u.shape[1]):
            state = decay * state + u[:, t]  # 対角の線形再帰
            outs.append(state)
        s = torch.stack(outs, dim=1)
        h = h + self.out(s * torch.sigmoid(self.gate(a)))
        f = self.ffn_norm(h)
        return h + self.ffn_down(F.silu(self.ffn_gate(f)) * self.ffn_up(f))

    # {"責務":{"step":"新しい一つの位置を、前の状態（キャッシュ）から一回の再帰で計算する（U270 の拡張）"},
    #  "引数":{"h":"新しい位置の表現（B, 1, d）","state":"前の状態（B, d）。最初は None（零）"},
    #  "戻り値":"（新しい表現, 新しい状態）","補足":["forward の一位置ずつの結果と同じ値になる"]}
    def step(self, h, state=None):
        a = self.norm(h)
        u = self.inp(a)
        prev = torch.zeros_like(u[:, 0]) if state is None else state
        state = torch.sigmoid(self.decay_raw) * prev + u[:, 0]
        h = h + self.out(state.unsqueeze(1) * torch.sigmoid(self.gate(a)))
        f = self.ffn_norm(h)
        return h + self.ffn_down(F.silu(self.ffn_gate(f)) * self.ffn_up(f)), state


# {"責務":{"HybridLM":"線形状態の層と注意の層を交互に重ねた言語モデル（偶数番目が StateBlock、奇数番目が LlamaBlock。U463）"},
#  "フィールド":{"tok":"埋め込み","blocks":"層の列（偶数番目が StateBlock、奇数番目が LlamaBlock）","norm":"最後の正規化","head":"出力層"},
#  "補足":["層が 1 つの時は線形状態だけになる（注意は 2 層目以降）","注意の層は RoPE と GQA（kv_heads）を使う"]}
class HybridLM(nn.Module):
    # {"責務":{"__init__":"層を交互に作る"},"引数":{"d":"次元","layers":"層の数","heads":"注意の頭の数","vocab":"語彙の数","kv_heads":"K・V の頭の数（None は heads と同じ）"}}
    def __init__(self, d, layers, heads, vocab=VOCAB, kv_heads=None):
        super().__init__()
        self.heads = heads
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(StateBlock(d) if i % 2 == 0 else LlamaBlock(d, heads, kv_heads) for i in range(layers))
        self.norm = RMSNorm(d)
        self.head = nn.Linear(d, vocab, bias=False)

    # {"責務":{"lora_linears":"LoRA の対象（全結合）を挙げる。hybrid は出力層だけに当てるため空"},"戻り値":{"items":"空の列"}}
    def lora_linears(self):
        return []

    # {"責務":{"forward":"語彙の列から、各位置の次の語彙の予測（ロジット）を出す"},"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"}}
    def forward(self, x):
        b, t = x.shape
        h = self.tok(x)
        cos, sin = rope_angles(t, h.shape[-1] // self.heads, x.device)
        for blk in self.blocks:
            h = blk(h) if isinstance(blk, StateBlock) else blk(h, cos, sin)
        return self.head(self.norm(h))

    # {"責務":{"step":"一つの新しい語彙を、キャッシュを使って最後の位置のロジットにする（U270 の拡張）"},
    #  "処理":["StateBlock には状態、LlamaBlock には（鍵, 値）をキャッシュとして渡す"],
    #  "引数":{"x":"語彙の番号（batch, 1）","pos":"今の位置の番号","caches":"層ごとのキャッシュ。最初は None の並び"},
    #  "戻り値":"（ロジット（batch, 語彙）, 新しいキャッシュのリスト）"}
    def step(self, x, pos, caches):
        h = self.tok(x)
        cos, sin = rope_angles(pos + 1, h.shape[-1] // self.heads, x.device)
        cos, sin = cos[pos:pos + 1], sin[pos:pos + 1]
        new = []
        for blk, c in zip(self.blocks, caches):
            if isinstance(blk, StateBlock):
                h, c2 = blk.step(h, c)
            else:
                h, c2 = blk.step(h, cos, sin, c)
            new.append(c2)
        return self.head(self.norm(h))[:, -1], new


# {"責務":{"LSTMLM":"LSTM の言語モデル（比較用の、Transformer 以外の古典的な系列モデル）"}}
class LSTMLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"LSTM の層の数"}}
    def __init__(self, d, layers, vocab=VOCAB):
        super().__init__()
        self.tok = nn.Embedding(vocab, d)
        self.rnn = nn.LSTM(d, d, num_layers=layers, batch_first=True)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の列から、各位置の次の語彙の予測（ロジット）を出す"},"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, VOCAB）"}}
    def forward(self, x):
        h, _ = self.rnn(self.tok(x))
        return self.head(h)


# {"責務":{"GRULM":"GRU の言語モデル（Transformer 以外の系列モデル。LSTM と同じ役割で、ゲートが一つ少ない）"}}
class GRULM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"GRU の層の数","vocab":"語彙の数"}}
    def __init__(self, d, layers, vocab=VOCAB):
        super().__init__()
        self.tok = nn.Embedding(vocab, d)
        self.rnn = nn.GRU(d, d, num_layers=layers, batch_first=True)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の列から、各位置の次の語彙の予測（ロジット）を出す"},"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"}}
    def forward(self, x):
        h, _ = self.rnn(self.tok(x))
        return self.head(h)


# {"責務":{"make_model":"設定から言語モデルを作る"},"引数":{"cfg":"検査済みの設定"},"戻り値":{"model":"nn.Module"}}
# {"責務":{"make_model":"config の arch から言語モデルを作る（ssm は U682、small_encoder は U901 の蒸留の生徒の読み直し用）"},"引数":{"cfg":"arch・d_model・n_layer・n_head・vocab_merges などの設定"},"戻り値":"nn.Module"}
def make_model(cfg):
    vocab = cfg["vocab_size"] if cfg.get("tokenizer") == "ids" else VOCAB + cfg["vocab_merges"]  # ids は HF の語彙の大きさ（U305）
    if cfg["arch"] == "lstm":
        return LSTMLM(cfg["d_model"], cfg["n_layer"], vocab)
    if cfg["arch"] == "gru":
        return GRULM(cfg["d_model"], cfg["n_layer"], vocab)
    if cfg["arch"] == "s4":  # 対角近似の状態空間の層を重ねる（AR01）。埋め込みと語彙の線形層は他の arch と同じ形
        return s4_arch.S4LM(cfg["d_model"], cfg["n_layer"], vocab)
    if cfg["arch"] == "llama":
        return LlamaLM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab, cfg.get("n_kv_head"))
    if cfg["arch"] == "moe":  # 目標の総数と有効数から expert の数と幅を決めて作る（U545）
        try:
            return moe.build(sys.modules[__name__], cfg, vocab)
        except ValueError as e:
            fail(str(e))
    if cfg["arch"] == "ssm":  # 蒸留で作った SSM の生徒（U682）。語彙の大きさと d_model だけで決まる
        return ssm.SSM(vocab, cfg["d_model"])
    if cfg["arch"] == "small_encoder":  # 蒸留の符号化器の生徒（U901）。distill は trainer を読むため、使う時に読む
        import distill
        return distill.SmallEncoder(vocab, cfg["d_model"], cfg["n_head"], cfg["context"])
    if cfg["arch"] == "hybrid":
        return HybridLM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab, cfg.get("n_kv_head"))
    if cfg["arch"] == "hyena":  # 長距離畳み込みの言語モデル（AR02）。hyena_arch は torch を要するため、使う時に読む
        import hyena_arch
        return hyena_arch.HyenaLM(cfg["d_model"], cfg["n_layer"], vocab)
    if cfg["arch"] == "retnet":  # 減衰つきの保持の言語モデル（AR04）。retnet_arch は torch を要するため、使う時に読む
        import retnet_arch
        return retnet_arch.RetNetLM(cfg["d_model"], cfg["n_layer"], vocab, cfg["n_head"])
    if cfg["arch"] == "rwkv":  # RWKV 風の線形の再帰状態の言語モデル（AR03）。rwkv_arch は torch を要するため、使う時に読む
        import rwkv_arch
        return rwkv_arch.RWKVLM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab)
    if cfg["arch"] == "mamba":  # 選択的状態空間の言語モデル（AR05）。mamba_arch は torch を要するため、使う時に読む
        import mamba_arch
        return mamba_arch.MambaLM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab)
    if cfg["arch"] == "xlstm":  # 指数ゲートつき mLSTM の言語モデル（AR06）。xlstm_arch は torch を要するため、使う時に読む
        import xlstm_arch
        return xlstm_arch.XLSTMLM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab)
    if cfg["arch"] == "mamba2":  # 構造化状態空間の双対形の言語モデル（AR07）。mamba2_arch は torch を要するため、使う時に読む
        import mamba2_arch
        return mamba2_arch.Mamba2LM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab)
    if cfg["arch"] == "ttt":  # 推論時に内部を学習する系の言語モデル（AR08）。ttt_arch は torch を要するため、使う時に読む
        import ttt_arch
        return ttt_arch.TTTLM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab)
    if cfg["arch"] == "gated_deltanet":  # ゲート付きのデルタ則の記憶更新（AR09）。gated_deltanet_arch は torch を要するため、使う時に読む
        import gated_deltanet_arch
        return gated_deltanet_arch.GatedDeltaNetLM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab)
    if cfg["arch"] == "titans":  # 塊ごとに更新される長期記憶の言語モデル（AR10）。titans_arch は torch を要するため、使う時に読む
        import titans_arch
        return titans_arch.TitansLM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab)
    if cfg["arch"] == "rwkv7":  # 動的な状態更新を持つ RWKV（AR11）。rwkv7_arch は torch を要するため、使う時に読む
        import rwkv7_arch
        return rwkv7_arch.RWKV7LM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab)
    if cfg["arch"] == "hnet":  # 固定規則の区切りによる階層の言語モデル（AR12）。hnet_arch は torch を要するため、使う時に読む
        import hnet_arch
        return hnet_arch.HNetLM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab)
    model = TransformerLM(cfg["d_model"], cfg["n_layer"], cfg["n_head"], cfg["context"], vocab)
    if cfg.get("tie_weights"):
        model.tie_weights()  # 埋め込みと出力層で同じ重みを使う（パラメータ数が減る）
    model.grad_checkpoint = bool(cfg.get("grad_checkpoint"))
    return model


# {"責務":{"batch":"学習用の窓を、ランダムに batch 個取る"},
#  "引数":{"tokens":"語彙の列","ctx":"窓の長さ","size":"件数","gen":"乱数の生成器"},"戻り値":{"x":"入力","y":"1つずらした正解"}}
def batch(tokens, ctx, size, gen):
    # 開始位置 i は、正解の末尾 i+ctx が最後の語彙（len-1）を含むよう、0 から len-ctx-1 まで取る
    starts = torch.randint(0, len(tokens) - ctx, (size,), generator=gen)
    x = torch.stack([tokens[i : i + ctx] for i in starts.tolist()])
    y = torch.stack([tokens[i + 1 : i + ctx + 1] for i in starts.tolist()])
    return x, y


# {"責務":{"set_eval_mode":"評価の前にモデルを評価の状態にする。LoRA を全結合に当てた時は、高速経路を避けるため train の状態にする（ドロップアウトは 0 なので結果は同じ）"},
#  "引数":{"model":"モデル"},"戻り値":{"なし":"モデルの状態だけを変える"}}
def set_eval_mode(model):
    # 全結合に LoRA を当てたモデルは、評価の高速経路が補正を通らないため、train の状態で評価する
    if any(isinstance(m, LoRALinear) for m in model.modules()):
        model.train()
    else:
        model.eval()


# {"責務":{"evaluate_loss":"検証用の語彙の列を重ならない窓に切り、平均の損失を出す"},
#  "引数":{"model":"言語モデル","tokens":"語彙の列","ctx":"窓の長さ","size":"一度に計算する件数","device":"計算装置"},
#  "戻り値":{"loss":"1語彙あたりの平均の損失（自然対数）"}}
def evaluate_loss(model, tokens, ctx, size, device):
    loss, _ = evaluate_loss_counted(model, tokens, ctx, size, device)
    return loss


# {"責務":{"evaluate_loss_counted":"検証の損失（平均）と、予測に使った次の文字の数を返す"},
#  "引数":{"model":"モデル","tokens":"データ（文字の列）","ctx":"文脈の長さ","size":"一度に通す窓の数","device":"計算の場所"},
#  "戻り値":{"loss":"平均の損失","count":"予測に使った文字の数"},"エラー":{"InputError":"データが文脈より短い時"}}
def evaluate_loss_counted(model, tokens, ctx, size, device):
    starts = list(range(0, len(tokens) - ctx, ctx))
    # 末尾の正解（len-1）を必ず含めるため、最後の開始位置を足す（stride の端数の分）
    if starts and starts[-1] != len(tokens) - ctx - 1:
        starts.append(len(tokens) - ctx - 1)
    if not starts:
        fail("検証データが短すぎます（context より長いデータにしてください）")
    total, count = 0.0, 0
    set_eval_mode(model)
    with torch.no_grad():
        for k in range(0, len(starts), size):
            part = starts[k : k + size]
            x = torch.stack([tokens[i : i + ctx] for i in part]).to(device)
            y = torch.stack([tokens[i + 1 : i + ctx + 1] for i in part]).to(device)
            logits = model(x)
            total += F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.reshape(-1), reduction="sum").item()
            count += y.numel()
    model.train()
    return total / count, count


# {"責務":{"lr_at":"学習率の規則（lr_schedule）から、その step の学習率を決める（U209・U343）"},
#  "処理":["constant なら lr のまま","warmup_steps 以内は直線に上げる（constant 以外の規則で共通）","linear なら、warmup_steps の後で lr から最後の step の 0 まで直線に減衰する","step なら、step_size（None は steps の 1/3）ごとに lr へ gamma を掛ける（step は 1 から数える）","warmup_cosine なら、warmup_steps の後で steps の終わりまでコサインで lr の 10% まで下げる"],
#  "引数":{"cfg":"設定","step":"今の step（1 から始まる）"},"戻り値":{"lr":"学習率（正の数）"},
#  "補足":["step 規則の減衰は warmup_steps と無関係に 1 step 目から数えるため、ウォームアップの直後に段差が出ることがある"]}
def lr_at(cfg, step):
    if cfg["lr_schedule"] == "constant":
        return cfg["lr"]
    warm = cfg["warmup_steps"]
    if warm > 0 and step <= warm:
        return cfg["lr"] * step / warm
    if cfg["lr_schedule"] == "linear":
        # ウォームアップの後を 0 まで直線に減らす。最後の step で 0 になる
        span = max(1, cfg["steps"] - warm)
        progress = min(1.0, max(0.0, (step - warm) / span))
        return cfg["lr"] * (1.0 - progress)
    if cfg["lr_schedule"] == "step":
        # 間隔が既定（None）なら steps の 1/3（1 未満にならない）。1 step 目から間隔ごとに gamma を掛ける
        size = cfg["step_size"] if cfg["step_size"] is not None else max(1, cfg["steps"] // 3)
        return cfg["lr"] * cfg["gamma"] ** ((step - 1) // size)
    span = max(1, cfg["steps"] - warm)
    progress = min(1.0, max(0.0, (step - warm) / span))
    return cfg["lr"] * (0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress)))


# {"責務":{"make_optimizer":"学習手法（method）の名前から、最適化の道具を作る。手法を差し替える境界はここだけにする"},
#  "処理":["adamw は重み減衰（weight_decay、None は 0.01）の AdamW を作る","sgd は運動量 0.9・重み減衰（weight_decay、None は 0）の SGD を作る","知らない名前は INVALID_INPUT にする"],
#  "引数":{"params":"学習するパラメータの列","cfg":"設定（method・lr・weight_decay を使う。weight_decay が無い設定は None と同じ）"},"戻り値":{"opt":"オプティマイザ"},
#  "エラー":"method が adamw・sgd 以外なら INVALID_INPUT"}
def make_optimizer(params, cfg):
    if cfg["method"] == "adamw":
        wd = cfg.get("weight_decay")
        return torch.optim.AdamW(params, lr=cfg["lr"], weight_decay=0.01 if wd is None else float(wd))
    if cfg["method"] == "sgd":
        wd = cfg.get("weight_decay")
        if wd is None:  # 従来の SGD は重み減衰なし。引数を足さず従来と同じ呼び出しにする
            return torch.optim.SGD(params, lr=cfg["lr"], momentum=0.9)
        return torch.optim.SGD(params, lr=cfg["lr"], momentum=0.9, weight_decay=float(wd))
    fail("method は adamw か sgd を指定してください")


# {"責務":{"arch_signature":"チェックポイントが同じ学習の途中のものか確かめる為の、構造と学習条件の要約を作る"},
#  "処理":["構造（arch・次元・層・頭・文脈）と、結果を変える学習条件（seed・lr・batch_size）・データの大きさを入れる",
#    "steps は入れない（途中で延ばして再開できるようにする）"],
#  "引数":{"cfg":"設定","train_bytes":"学習データの大きさ"},"戻り値":{"sig":"要約（辞書）"}}
def arch_signature(cfg, train_bytes):
    return {"arch": cfg["arch"], "method": cfg["method"], "vocab_merges": cfg["vocab_merges"], "d_model": cfg["d_model"], "n_layer": cfg["n_layer"],
            "n_head": cfg["n_head"], "context": cfg["context"], "seed": cfg["seed"], "lr": cfg["lr"],
            "lora_rank": cfg["lora_rank"], "lora_target": cfg["lora_target"],
            "batch_size": cfg["batch_size"], "grad_accum": cfg["grad_accum"],
            "tie_weights": cfg["tie_weights"], "train_bytes": train_bytes,
            **({"n_kv_head": cfg["n_kv_head"]} if "n_kv_head" in cfg else {}),  # 従来の署名は変えない（U470）
            # 学習率の規則が減衰を含む時は、全体の反復数で減衰の形が決まるため、再開でも同じ反復数を求める（U302）
            "lr_schedule": cfg["lr_schedule"], "warmup_steps": cfg["warmup_steps"],
            "schedule_steps": cfg["steps"] if cfg["lr_schedule"] != "constant" else None}


HEADROOM_EVERY = 50  # 余力判定を走行中に行う間隔（反復数）。要求の headroom_every で上書きできる（U661）。実測の根拠は無い（未確定）
GPU_POLL_EVERY = 10  # 他の作業の GPU 使用を調べる間隔（反復数）。nvidia-smi を毎回呼ばないため。実測の根拠は無い（未確定）


# {"責務":{"apply_parallel_setting":"並列数の指定を、資源方式の上限の内で実際の値に丸め、torch のスレッド数と読込みのワーカー数へ渡す（U931）"},
#  "処理":["cfg に headroom_parallel が無ければ None を返し、何もしない（既定のまま）","上限は threads の指定と、resource_modes の idle_threads・busy_threads（0 はコア数）のうち小さい方。上限が無ければ 0","resources.clamp_parallel で丸め、resources.apply_parallel でスレッド数へ合わせる"],
#  "引数":{"cfg":"開始時に余力の判定を重ねた学習設定（headroom_parallel を読む）","req":"学習の要求（resource_modes を読む）"},
#  "戻り値":{"parallel":"実際の並列数（読込みのワーカー数にも使う）。指定が無ければ None"},
#  "副作用":{"プロセス":"torch のスレッド数を変える","出力":"スレッド数を合わせられない時は warning を出す"},
#  "補足":"resource_modes の検査が誤りなら上限には使わず、後段の make_resource_modes が誤りを報告する"}
def apply_parallel_setting(cfg, req):
    requested = cfg.get("headroom_parallel")
    if requested is None:
        return None
    cores = os.cpu_count() or 1
    caps = [cfg["threads"]] if cfg.get("threads", 0) else []
    raw = req.get("resource_modes")
    if isinstance(raw, dict):
        try:
            m = resource_modes.validate_modes(raw)
            caps += [m["idle_threads"], m["busy_threads"] or cores]
        except resource_modes.ResourceModeError:
            pass  # 誤りは make_resource_modes が報告する
    value = resources.clamp_parallel(requested, cores, min(caps) if caps else 0)
    if not resources.apply_parallel(value):
        emit("warning", {"message": "並列数をスレッド数へ合わせられませんでした（既定のまま続けます）"})
    return value


# {"責務":{"make_resource_modes":"要求の resource_modes から、学習の途中で GPU 使用を調べる ResourceModes を作る（U450）"},
#  "処理":["resource_modes が無い（None）なら None を返し、既存の動きを変えない","辞書でなければ INVALID_INPUT","resource_modes.ResourceModes に pause_file と一緒に渡して検査する","退避が使えない時の警告は warning として通知する"],
#  "引数":{"req":"学習の要求","cfg":"検査済みの学習設定（pause_file を読む）"},
#  "戻り値":{"modes":"ResourceModes。設定が無ければ None"},
#  "副作用":{"外部":"退避が有効な時、検知の確認で nvidia-smi を 1 回呼ぶ","出力":"警告があれば warning を出す"},
#  "エラー":{"InputError":"resource_modes が辞書でない、または設定の誤り"}}
def make_resource_modes(req, cfg):
    raw = req.get("resource_modes")
    if raw is None:
        return None
    if not isinstance(raw, dict):
        fail("resource_modes は辞書で指定してください")
    try:
        modes = resource_modes.ResourceModes(dict(raw, pause_file=cfg["pause_file"]))
    except resource_modes.ResourceModeError as e:
        fail(str(e))
    for w in modes.warnings:
        emit("warning", {"message": w})
    return modes


# {"責務":{"reread_live_modes":"checkpoint の区間の境目で、走行中に変わった上限を読み直して次の区間から適用する（U831）"},
#  "処理":["発行された上限の版が前回から変わっていなければ何もしない","変わっていれば発行された設定を ResourceModes.reload に渡す","誤りの時は警告を出し、今の上限のまま学習を続ける"],
#  "引数":{"modes":"学習が持つ ResourceModes","seen":"前回読み直した時の版"},
#  "戻り値":{"version":"今読んだ版（次の読み直しの比較に使う）"},
#  "副作用":{"プロセス":"上限が変わった時だけ優先度・スレッド数を変えることがある","出力":"誤りの時は warning を出す"}}
def reread_live_modes(modes, seen):
    ver = resource_modes.live_version()
    if ver == seen:
        return seen  # 変わっていなければ、今までと同じ動き
    try:
        modes.reload(resource_modes.live_settings())
    except resource_modes.ResourceModeError as e:
        emit("warning", {"message": f"走行中の資源の設定は反映しませんでした: {e}"})
    return ver


# {"責務":{"save_checkpoint":"学習の途中の状態を一時ファイル経由で保存する（途中で壊れないように置き換える）"},
#  "引数":{"path":"保存先","model":"モデル","opt":"オプティマイザ","step":"完了した step","curve":"損失の推移",
#    "gen":"データの乱数の生成器","sig":"構造の要約"}}
def save_checkpoint(path, model, opt, step, curve, gen, sig, early=None):
    # {"責務":{"save_checkpoint":"学習の途中の状態を一時ファイル経由で原子的に保存する（早期終了の状態も含む、U298）"},"引数":{"path":"保存先","model":"モデル","opt":"最適化器","step":"反復","curve":"損失の曲線","gen":"乱数","sig":"構造の署名","early":"早期終了の状態（省略可）"},"戻り値":{"none":"なし"},"副作用":{"ファイル":"path を書く"}}
    state = {"model": model.state_dict(), "optim": opt.state_dict(), "step": step, "curve": curve,
             "gen_state": gen.get_state(), "cpu_rng": torch.get_rng_state(), "signature": sig, "early": early}
    tmp = path + ".tmp"
    try:
        torch.save(state, tmp)
    except BaseException:
        # 書けなかった一時ファイルは消し、既存の checkpoint は触らない
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    os.replace(tmp, path)


# {"責務":{"checkpoint_need_bytes":"定期保存の見込みバイト数を、モデルと最適化器の状態の大きさから概算する（U481）"},
#  "引数":{"model":"モデル","opt":"最適化器"},"戻り値":{"bytes":"見込みバイト数（概算）"}}
def checkpoint_need_bytes(model, opt):
    total = 0
    for t in list(model.state_dict().values()):
        if torch.is_tensor(t):
            total += t.numel() * t.element_size()
    for st in opt.state.values():
        for t in st.values():
            if torch.is_tensor(t):
                total += t.numel() * t.element_size()
    return total


# {"責務":{"apply_checkpoint_limit":"定期保存のたびに、保存済みの世代を checkpoint_limit.select_checkpoints で選び、残さないものを消す（U3303）"},
#  "処理":["keep_checkpoints と checkpoint_max_bytes が両方とも省略（None か 0）なら何もしない","世代の一覧を作り、損失が最小の世代を最良の印にする（keep_best の時だけ）","select_checkpoints で残す名前と削る名前を決める","最新の世代は削る対象から外す（学習を再開できるよう守る）","削る世代を消す。消せなくても学習は止めず、警告を返す"],
#  "引数":{"out_dir":"保存先（この直下の世代ファイルだけを対象にする）","cfg":"学習の設定（keep_checkpoints と checkpoint_max_bytes を読む）","losses":"反復数から損失への辞書","keep_best":"最良の世代を残すか"},
#  "戻り値":{"warnings":"警告の文字列の一覧（無ければ空）"},
#  "副作用":{"ファイル":"保存先の世代ファイルを消す。それ以外には触れない"},
#  "エラー":"消せない世代は警告にする（例外にしない）",
#  "補足":"cfg の checkpoint_max_bytes は既定で 0 が入るが、0 は上限なしとして扱う（要求で明示された 0 は settings で拒否済み）"}
def apply_checkpoint_limit(out_dir, cfg, losses, keep_best):
    warnings = []
    keep_count = cfg.get("keep_checkpoints")
    max_bytes = cfg.get("checkpoint_max_bytes") or 0
    if keep_count is None and not max_bytes:
        return warnings

    gens = checkpoint_retention.list_generations(out_dir)
    if not gens:
        return warnings
    steps = [g[0] for g in gens]
    latest_name = os.path.basename(gens[-1][1])  # 一覧は反復数の昇順なので、最後が最新

    # 損失が分かっている中で最小の世代を最良の印にする（同値なら新しい方。protected_steps と同じ規則）
    best_step = None
    if keep_best:
        known = [(losses[s], -s) for s in steps
                 if isinstance(losses.get(s), (int, float)) and not isinstance(losses.get(s), bool)]
        if known:
            best_step = -min(known)[1]

    items = [{"name": os.path.basename(path), "order": step, "bytes": size, "best": step == best_step}
             for step, path, size, _ in gens]
    # 上限が省略された側は、全部が収まる値にして無効化する
    limit_count = keep_count if keep_count is not None else len(items)
    limit_bytes = max_bytes if max_bytes else sum(it["bytes"] for it in items)
    chosen = checkpoint_limit.select_checkpoints(items, limit_count, limit_bytes)

    for name in chosen["drop"]:
        if name == latest_name:  # 最新は選択の結果によらず残す
            continue
        try:
            os.remove(os.path.join(out_dir, name))
        except OSError as e:
            warnings.append(f"世代 {name} を消せませんでした（{e}）")  # 学習は止めず、警告だけ残す
    return warnings


# {"責務":{"_check_gate_keys":"run_window・plan_keep_max_count・plan_keep_max_bytes の形を検査する（U3801・U3806）"},
#  "処理":["run_window が None でなければ start・end が 0〜23 の int か確かめる","上限は None でなければ 1 以上の int か確かめる"],
#  "引数":{"cfg":"学習設定（辞書）"},"戻り値":"なし（不正なら InputError）","エラー":{"InputError":"形・範囲が正しくない"}}
def _check_gate_keys(cfg):
    win = cfg.get("run_window")
    if win is not None:
        if not isinstance(win, dict) or set(win) != {"start", "end"}:
            fail("run_window は start と end（時）を持つ辞書で指定してください")
        for k in ("start", "end"):
            if not is_int(win[k]) or not 0 <= win[k] <= 23:
                fail(f"run_window.{k} は 0〜23 の整数で指定してください")
        if win["start"] == win["end"]:
            fail("run_window の start と end は別の時にしてください")
    for key in ("plan_keep_max_count", "plan_keep_max_bytes", "retention_max_count", "retention_max_bytes"):
        v = cfg.get(key)
        if v is not None and (not is_int(v) or v < 1):
            fail(f"{key} は 1 以上の整数で指定してください（省略すると何もしません）")


# {"責務":{"read_gate_hour":"時間帯の判定に使う今の時（0〜23）を返す（U3801）"},
#  "戻り値":{"hour":"ローカル時刻の時"},"補足":"試験では差し替えて時計を固定する"}
def read_gate_hour():
    return time.localtime().tm_hour


# {"責務":{"gate_should_pause":"run_window があれば schedule_gate.action_for で、実行中の学習を止めるべきか返す（U3801）"},
#  "処理":["run_window が無ければ False（従来どおり）","running=True として判定し pause なら True"],
#  "引数":{"cfg":"学習設定","hour":"今の時（0〜23）"},"戻り値":{"pause":"止めるなら True"},"副作用":{"対象":"なし"}}
def gate_should_pause(cfg, hour):
    win = cfg.get("run_window")
    if win is None:
        return False
    return schedule_gate.action_for(hour, win["start"], win["end"], True) == "pause"


# {"責務":{"ngram_train_gated":"N-gram の学習を、時間帯（run_window）の判定の内でだけ行う（W42）。時間帯の外なら成果物を書かずに止まり、保存先と理由を返す"},
#  "処理":["run_window の形を _check_gate_keys で検査する","run_window が無ければ従来どおり ngram.ngram_train を呼ぶ","今の時で gate_should_pause を調べ、外なら止まった記録（保存先・理由）を返す","時間帯の内なら ngram.ngram_train を呼ぶ"],
#  "引数":{"req":"ngram_train と同じ入力（run_window を含めてよい）"},
#  "戻り値":{"result":"従来の結果。止まった時は paused・paused_by_gate・paused_step・reason・out_dir を持つ辞書"},
#  "副作用":{"ファイル":"時間帯の内でだけ ngram.json を書く（止まった時は書かない）"},
#  "エラー":{"InputError":"run_window の形が正しくない"}}
def ngram_train_gated(req):
    _check_gate_keys(req)
    if gate_should_pause(req, read_gate_hour()):
        # 時間帯の外（W42）。N-gram は一度に作るので途中保存は無く、保存先と理由だけ返す
        out_dir = req.get("out_dir")
        emit("paused_by_gate", {"step": 0, "steps": 0, "reason": "outside_window"})
        return {"out_dir": out_dir, "paused": True, "paused_by_gate": True, "paused_step": 0,
                "checkpoint": None, "reason": "outside_window"}
    return ngram.ngram_train(req)  # 時間帯の内、または時間帯なし（従来どおり）


# {"責務":{"apply_plan_keep":"保存後に checkpoint_limits.plan_keep で削る世代を決め、記録してから保存先の中だけで消す（U3806）"},
#  "処理":["上限が両方とも None なら何もしない","世代の一覧から plan_keep で削除名を得る","削除名を emit で記録する","一覧にあり、保存先の直下にある実ファイルだけを消す"],
#  "引数":{"out_dir":"保存先","cfg":"学習設定"},"戻り値":{"deleted":"消した名前の一覧"},
#  "副作用":{"ファイル":"out_dir 直下の世代ファイルを消す","出力":"checkpoint_plan_keep を出す"},
#  "エラー":"消せない時は学習を止めず無視する"}
def apply_plan_keep(out_dir, cfg):
    max_count, max_bytes = cfg.get("plan_keep_max_count"), cfg.get("plan_keep_max_bytes")
    if max_count is None and max_bytes is None:
        return []
    gens = checkpoint_retention.list_generations(out_dir)
    items = [{"name": os.path.basename(path), "step": step, "bytes": size} for step, path, size, _ in gens]
    # 省略された側は全部が収まる値にして無効化する
    names = checkpoint_limits.plan_keep(items, max_count if max_count is not None else len(items) + 1,
                                        max_bytes if max_bytes is not None else sum(i["bytes"] for i in items) + 1)
    if not names:
        return []
    emit("checkpoint_plan_keep", {"delete": names})  # 削除の前に記録する
    root = os.path.realpath(out_dir)
    known = {i["name"] for i in items}
    deleted = []
    for name in names:
        path = os.path.join(out_dir, name)
        # 一覧にある名前で、実体が保存先の直下にあるものだけを消す
        if name not in known or os.path.dirname(os.path.realpath(path)) != root:
            continue
        try:
            os.remove(path)
            deleted.append(name)
        except OSError:
            pass
    return deleted


# {"責務":{"apply_checkpoint_cap":"保存のたびに checkpoint_cap.plan_cap で消す世代を決め、記録してから保存先の中だけで消す（Z111）"},"処理":["件数と容量の上限が両方とも 0 以下なら何もしない","世代の一覧に更新時刻を付けて plan_cap で削除名を得る","最新の世代は削除から外す","削除名を emit で記録する","一覧にあり、保存先の直下にある実ファイルだけを消す"],"引数":{"out_dir":"保存先","cfg":"学習設定（cap_max_count と cap_max_bytes を読む）"},"戻り値":{"deleted":"消した名前の一覧"},"副作用":{"ファイル":"out_dir 直下の世代ファイルを消す","出力":"checkpoint_cap を出す"},"エラー":"消せない時は学習を止めず無視する"}
def apply_checkpoint_cap(out_dir, cfg):
    # 上限が省略（None）や 0 以下の時は無効
    max_count = cfg.get("cap_max_count") or 0
    max_bytes = cfg.get("cap_max_bytes") or 0
    if max_count <= 0 and max_bytes <= 0:
        return []
    gens = checkpoint_retention.list_generations(out_dir)
    if not gens:
        return []
    items = [{"name": os.path.basename(path), "step": step, "mtime": os.path.getmtime(path), "bytes": size}
             for step, path, size, _ in gens]
    names = checkpoint_cap.plan_cap(items, max_count, max_bytes)
    # 最新の世代は、容量の上限が小さくても消さない（学習を再開できるよう守る）
    newest = max(items, key=lambda i: i["step"])["name"]
    names = [n for n in names if n != newest]
    if not names:
        return []
    emit("checkpoint_cap", {"delete": names})  # 削除の前に記録する
    root = os.path.realpath(out_dir)
    known = {i["name"] for i in items}
    deleted = []
    for name in names:
        path = os.path.join(out_dir, name)
        # 一覧にある名前で、実体が保存先の直下にあるものだけを消す
        if name not in known or os.path.dirname(os.path.realpath(path)) != root:
            continue
        try:
            os.remove(path)
            deleted.append(name)
        except OSError:
            pass
    return deleted


# {"責務":{"apply_retention_plan":"保存のたびに checkpoint_retention.plan_retention で削除対象を決め、記録してから保存先の中だけで消す（W01）"},
#  "処理":["件数と容量の両方が省略なら何もしない","世代の一覧を作り、省略された側は全部が収まる値にして無効化する","plan_retention の delete を削除名とする（最新は plan_retention が必ず残す）","削除名を emit で記録する","一覧にあり、保存先の直下にある実ファイルだけを消す"],
#  "引数":{"out_dir":"保存先","cfg":"学習設定（retention_max_count と retention_max_bytes を読む）"},
#  "戻り値":{"deleted":"消した名前の一覧"},
#  "副作用":{"ファイル":"out_dir 直下の世代ファイルを消す","出力":"checkpoint_retention を出す"},
#  "エラー":"消せない時（OSError）は学習を止めず無視する。上限の形が不正な時は ValueError を返す（_check_gate_keys で先に弾く）",
#  "補足":"enforce_retention が既存の経路で動くため、ここは明示された時だけ併用する。両方とも既定で省略なので、既存の挙動は変わらない"}
def apply_retention_plan(out_dir, cfg):
    max_count, max_bytes = cfg.get("retention_max_count"), cfg.get("retention_max_bytes")
    if max_count is None and max_bytes is None:
        return []
    gens = checkpoint_retention.list_generations(out_dir)
    if not gens:
        return []
    items = [{"name": os.path.basename(path), "step": step, "bytes": size} for step, path, size, _ in gens]
    total = sum(i["bytes"] for i in items)
    # 省略された側は全部が収まる値にして無効化する（plan_retention は 1 以上の int を要求する）
    plan = checkpoint_retention.plan_retention(items,
                                               max_count if max_count is not None else len(items) + 1,
                                               max_bytes if max_bytes is not None else total + 1)
    names = plan["delete"]
    if not names:
        return []
    emit("checkpoint_retention", {"delete": names})  # 削除の前に記録する
    root = os.path.realpath(out_dir)
    known = {i["name"] for i in items}
    deleted = []
    for name in names:
        path = os.path.join(out_dir, name)
        # 一覧にある名前で、実体が保存先の直下にあるものだけを消す
        if name not in known or os.path.dirname(os.path.realpath(path)) != root:
            continue
        try:
            os.remove(path)
            deleted.append(name)
        except OSError:
            pass
    return deleted


# {"責務":{"save_periodic_checkpoint":"定期保存を世代ファイルとして書き、最新の保存を更新し、保持上限を守る（U441）。退避の hook があれば保存の直前に書く先を決める（U481）"},
#  "処理":["hook があれば before_save(checkpoint, 見込み) を呼び、返った警告を checkpoint_warning として出す","保存の直前に空きの下限を確かめ、足りなければ古い世代を消す","世代ファイルを（退避時は退避先に）書き、checkpoint.pt を同じ実体にして置き換える","個数と合計容量の上限を超えた古い世代を消す","SpillError は学習を止めず、警告を出して保存を見送る","警告は warnings に足し、学習は止めない"],
#  "引数":{"out_dir":"保存先","ckpt_path":"最新の保存のパス","cfg":"設定","losses":"反復数から損失への辞書（更新する）","warnings":"警告の一覧（更新する）","model":"モデル","opt":"最適化器","step":"反復","curve":"損失の曲線","gen":"乱数","sig":"構造の署名","early":"早期終了の状態","hook":"CapacityHook か None（既定 None は従来どおり）","valid_loss":"この反復で測った検証の損失（U548）。有限の数なら最良の判定に使い、None なら学習の曲線の最後の損失を使う","thick":"分厚い検証（U571）の関数 thick(step, valid_loss) -> 報告の辞書、または None（既定。従来どおり何もしない）","thick_best":"真かつ報告が不合格の時、その反復を最良の候補から外す（U718）。既定 False は従来どおり"},
#  "戻り値":{"saved":"保存したら True、見送ったら False"},"副作用":{"ファイル":"世代ファイルと checkpoint.pt を書き、古い世代を消す","出力":"警告があれば checkpoint_warning を出す"}}
def save_periodic_checkpoint(out_dir, ckpt_path, cfg, losses, warnings, model, opt, step, curve, gen, sig, early, hook=None,
                             valid_loss=None, thick=None, thick_best=False):
    keep_best = cfg["checkpoint_keep_best"]
    new = []
    target = out_dir
    saved = True
    try:
        if hook is not None:
            plan = hook.before_save("checkpoint", checkpoint_need_bytes(model, opt))
            new += plan["warnings"]
            target = plan["dir"]
        pre = checkpoint_retention.ensure_free_space(out_dir, cfg["checkpoint_min_free_bytes"], keep_best, losses)
        new += pre["warnings"]
        gen_path = os.path.join(target, checkpoint_retention.generation_name(step))
        save_checkpoint(gen_path, model, opt, step, curve, gen, sig, early=early)
        checkpoint_retention.link_or_copy(gen_path, ckpt_path)
        if cfg.get("checkpoint_max_count") or cfg.get("checkpoint_max_total_bytes"):
            # 定期保存の直後の保持計画。上限が両方 0（既定）の時は計画の対象が無いので呼ばない（従来どおり何も出さない）
            apply_checkpoint_retention(out_dir, cfg, emit)
        if isinstance(valid_loss, (int, float)) and not isinstance(valid_loss, bool) and math.isfinite(valid_loss):
            losses[step] = valid_loss  # 最良は検証の損失で決める（U548）
        elif curve and isinstance(curve[-1].get("loss"), (int, float)):
            losses[step] = curve[-1]["loss"]  # 検証の損失が無い時は、従来どおり学習の損失
        post = checkpoint_retention.enforce_retention(out_dir, cfg["checkpoint_keep_last"], cfg["checkpoint_max_bytes"],
                                                      keep_best, losses)
        new += post["warnings"]
        new += apply_checkpoint_limit(out_dir, cfg, losses, keep_best)  # 明示された上限（U3303）。省略時は何もしない
        apply_plan_keep(out_dir, cfg)  # plan_keep の上限（U3806）。省略時は何もしない
        apply_checkpoint_cap(out_dir, cfg)  # 件数と容量の上限（Z111）。0 以下は無効
        apply_retention_plan(out_dir, cfg)  # plan_retention の上限（W01）。省略時は何もしない
    except Exception as e:  # 退避の失敗は学習を止めず、保存を見送る（hook が無い時は従来どおり例外を返す）
        if hook is None or not _is_spill_failure(e):
            raise
        new.append(f"退避の失敗のため、step {step} の定期保存を見送りました: {e}")
        saved = False
    for w in new:
        if w not in warnings:  # 同じ警告は繰り返さない
            warnings.append(w)
            emit("checkpoint_warning", {"step": step, "message": w})
    if thick is not None and saved:
        # 分厚い検証（U571）。明示された時だけ動き、報告を出す。不合格は警告として残し、学習は止めない
        report = thick(step, valid_loss)
        if report is not None:
            emit("thick_validation", {"step": step, "pass": report["pass"], "reasons": report["reasons"]})
            for r in report["reasons"]:
                w = f"step {step} の分厚い検証: {r}"
                if w not in warnings:
                    warnings.append(w)
            if thick_best and not report["pass"] and step in losses:
                losses[step] = math.inf  # 分厚い検証に落ちた反復は最良に選ばない（U718）。次回以降の保持判定に効く
    return saved


# {"責務":{"_is_spill_failure":"例外が退避の失敗（SpillError）かを返す"},"引数":{"e":"例外"},"戻り値":{"flag":"SpillError なら True"}}
def _is_spill_failure(e):
    import spill
    return isinstance(e, spill.SpillError)


# {"責務":{"write_model_card":"成果物のフォルダに、人が読める説明書（model_card.md）を書く"},
#  "処理":["設定・データの大きさ・学習の結果（検証の損失・複雑さ）・使い方を、日本語で書く","一時ファイル経由で置き換える"],
#  "引数":{"out_dir":"成果物のフォルダ","meta":"設定の記録","log":"学習の記録"}}
def write_model_card(out_dir, meta, log):
    ppl = safe_exp(log["valid_loss"])
    lines = [
        "# 言語モデルの成果物",
        "",
        f"- 構造: {meta['arch']}（d_model {meta['d_model']}・層 {meta['n_layer']}・頭 {meta['n_head']}・文脈 {meta['context']}）",
        f"- パラメータ数: {log['parameters']}（学習する数: {log.get('trainable_parameters', '不明')}）",
        (f"- 語彙: バイト（{meta['vocab_size']}）" if not meta.get("vocab_merges")
         else f"- 語彙: バイトペア符号化（統合 {meta['vocab_merges']} 回、語彙 {meta['vocab_size']}）"),
        f"- 学習手法: {meta.get('method', 'adamw')}",
        f"- 学習データ: {log['train_bytes']} バイト・検証データ: {log['valid_bytes']} バイト",
        f"- 検証の損失: {log['valid_loss']:.4f}・複雑さ（perplexity）: {ppl:.2f}",
        f"- 学習の時間: {log.get('seconds', '不明')} 秒（device: {log.get('device', '不明')}）",
    ]
    if meta.get("dataset_contract"):
        lines.append(f"- データ契約: {meta['dataset_contract']['id']}")
    lines += ["", "## 使い方", "",
              "生成と評価は、このフォルダを `model_dir` に指定して行う。重みは `model.pt`、設定は `config.json`。"]
    path = os.path.join(out_dir, "model_card.md")
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(tmp, path)


# {"責務":{"eta_seconds":"これまでの速さから、残りの学習にかかる時間を見込む"},
#  "引数":{"elapsed":"経過した秒","done":"済んだ step の数","total":"全体の step の数"},"戻り値":{"eta":"残りの秒（見込み）"}}
def eta_seconds(elapsed, done, total):
    if done <= 0 or elapsed <= 0:
        return None
    return round(elapsed / done * max(total - done, 0), 3)


# {"責務":{"check_contract":"データ契約（dataset_contract）を検査し、成果物へ記録する形にする"},
#  "処理":["無ければ None（契約なしの学習）","オブジェクトで、id が空でない文字列、inputs.text が type string の時だけ通す",
#    "言語モデルは文章（text）だけを使うため、他の入力は受け付けない"],
#  "引数":{"req":"入力（dataset_contract は任意）"},"戻り値":{"contract":"記録する要約（id と入力の名前）か None"}}
def check_contract(req):
    contract = req.get("dataset_contract")
    if contract is None:
        return None
    if not isinstance(contract, dict):
        fail("dataset_contract はオブジェクトで指定してください")
    inputs = contract.get("inputs")
    text = inputs.get("text") if isinstance(inputs, dict) else None
    if not isinstance(text, dict) or text.get("type") != "string":
        fail("dataset_contract は inputs.text（type: string）を持つ必要があります（言語モデルは文章だけを使います）")
    if not isinstance(contract.get("id"), str) or not contract["id"].strip():
        fail("dataset_contract.id は空でない文字列にしてください")
    return {"id": contract["id"], "inputs": ["text"]}


# {"責務":{"LoRALinear":"既存の線形層を、低ランクの補正つきで包む（基の重みは固定し、補正の二つの行列だけを学習する）"},
#  "フィールド":{"base":"包まれた線形層（固定）","lora_a":"低ランクの行列（rank×入力）","lora_b":"低ランクの行列（出力×rank、初めは0）"}}
class LoRALinear(nn.Module):
    # {"責務":{"__init__":"基の線形層を包み、低ランクの補正を作る"},"引数":{"base":"包む線形層","rank":"低ランクの大きさ"}}
    def __init__(self, base, rank):
        super().__init__()
        self.base = base
        for p in self.base.parameters():
            p.requires_grad = False
        self.lora_a = nn.Parameter(torch.randn(rank, base.in_features) / math.sqrt(base.in_features))
        self.lora_b = nn.Parameter(torch.zeros(base.out_features, rank))

    # {"責務":{"forward":"基の出力に、低ランクの補正を足す"},"引数":{"x":"入力"},"戻り値":{"y":"出力"}}
    def forward(self, x):
        return self.base(x) + F.linear(F.linear(x, self.lora_a), self.lora_b)


# {"責務":{"apply_lora":"LoRA を当てる。対象は出力層（head）だけ、または各層の注意の射影・全結合と出力層にする"},
#  "引数":{"model":"モデル","rank":"低ランクの大きさ","target":"head か all"},"戻り値":{"count":"包んだ層の数"},
#  "エラー":{"InputError":"出力層が線形層でない時"},
#  "補足":["all は注意の射影（qkv・proj）と全結合（linear1・linear2）と出力層を包む。注意は独立の線形層で計算するため、補正が通る","評価は set_eval_mode の規則（補正があれば train の状態）で行う。ドロップアウトは 0 なので結果は同じ"]}
def apply_lora(model, rank, target="head"):
    for p in model.parameters():
        p.requires_grad = False
    head = getattr(model, "head", None)
    if not isinstance(head, nn.Linear):
        fail("この構造には LoRA を当てられる出力層がありません")
    count = 0
    if target == "all":
        # モデルが挙げる全結合（親の層と属性の組）を包む。構造ごとの対象は lora_linears に任せる
        for parent, attr in model.lora_linears():
            setattr(parent, attr, LoRALinear(getattr(parent, attr), rank))
            count += 1
    model.head = LoRALinear(head, rank)
    return count + 1


# {"責務":{"merge_lora":"LoRA の補正を基の重みへ足し込み、通常の線形層へ戻す（成果物の形を変えないため）"},
#  "引数":{"model":"LoRA を当てたモデル"},"戻り値":{"model":"通常の線形層だけのモデル（同じ物）"}}
def merge_lora(model):
    for parent in list(model.modules()):
        for child_name, child in list(parent.named_children()):
            if isinstance(child, LoRALinear):
                with torch.no_grad():
                    child.base.weight += child.lora_b @ child.lora_a
                for p in child.base.parameters():
                    p.requires_grad = True
                setattr(parent, child_name, child.base)
    return model


# {"責務":{"load_initial_weights":"既存の成果物の重みを、微調整の出発点として読み込む（構造が合う時だけ）"},
#  "処理":["config.json の構造（arch・次元・層・頭・文脈）が今の設定と一致するか確かめる","一致する時だけ model.pt を読む"],
#  "引数":{"model":"読み込み先のモデル","model_dir":"既存の成果物のフォルダ","cfg":"今の設定","device":"置く場所"}}
def load_initial_weights(model, model_dir, cfg, device):
    with open(os.path.join(model_dir, "config.json"), encoding="utf-8") as f:
        old = json.load(f)
    if (any(old.get(k) != cfg[k] for k in ("arch", "d_model", "n_layer", "n_head", "context"))
            or old.get("n_kv_head", old.get("n_head")) != cfg.get("n_kv_head", cfg["n_head"])):
        fail("既存のモデルと構造（arch・次元・層・頭・文脈）が違うため、微調整の出発点にできません")
    state = remap_legacy_state(torch.load(os.path.join(model_dir, "model.pt"), map_location=device, weights_only=True))
    model.load_state_dict(state)


import run_stop  # 評価の op を停止の登録で包む（N307）
from run_stop import STOP_LOCK, ACTIVE_RUNS  # 停止要求の登録簿と錠は run_stop と共有する（U482・N306）


# {"責務":{"stop_key":"学習の要求から、停止要求の宛先（out_dir の絶対パス）を作る"},
#  "処理":["out_dir が文字列なら絶対パスにして返す","無い・文字列でない時は None"],
#  "引数":{"out_dir":"要求の out_dir"},"戻り値":"絶対パス、または None"}
def stop_key(out_dir):
    if not isinstance(out_dir, str) or not out_dir:
        return None
    return os.path.abspath(out_dir)


# {"責務":{"request_stop":"実行中の学習へ停止を要求する（U482）"},
#  "処理":["その out_dir の学習が実行中の時だけ、停止の印を立てる","実行中でなければ何もしない（次の学習へ持ち越さない）"],
#  "引数":{"out_dir":"止めたい学習の out_dir"},"戻り値":{"accepted":"実行中の学習に印を立てられたら真"},
#  "副作用":{"メモリ":"停止の印を立てる"}}
def request_stop(out_dir):
    key = stop_key(out_dir)
    with STOP_LOCK:
        ev = ACTIVE_RUNS.get(key) if key else None
        if ev is None:
            return False
        ev.set()
        return True


# {"責務":{"check_dataset_manifest":"学習の前に、指定された dataset の manifest と入力ファイルの一致を検査する（U558）"},
#  "処理":["dataset_manifest が無ければ何もしない（従来どおり）","manifest の JSON を読む","dataset_files（無ければ dataset）の各ファイルを verify_manifest に通す","不一致なら日本語で止める"],
#  "引数":{"req":"入力（dataset_manifest: manifest のパス、dataset_files: 検査するファイルの列、dataset: 既定の検査対象）"},"戻り値":{"なし":"一致した時・指定が無い時は何も返さない"},
#  "エラー":{"InputError":"manifest が読めない・形が不正・入力が一致しない・検査対象のファイルが無い時"},
#  "補足":"pipeline_run の train 手順も OPS 経由でこの検査を通る。学習ロジックは変えない"}
def check_dataset_manifest(req):
    path = req.get("dataset_manifest") if isinstance(req, dict) else None
    if path is None:
        return
    if not isinstance(path, str) or path == "":
        fail("dataset_manifest は空でない文字列（manifest のパス）で指定してください")
    if not os.path.isfile(path):
        fail(f"dataset の manifest が見つかりません: {path}")
    try:
        with open(path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
    except (OSError, ValueError) as e:
        fail(f"dataset の manifest を読めません: {e}")
    files = req.get("dataset_files")
    if files is None:
        files = [need_str(req, "dataset")]
    try:
        result = dataset_manifest.verify_manifest(manifest, files)
    except ValueError as e:
        fail(f"dataset の manifest を検査できません: {e}")
    if not result["ok"]:
        kinds = {"missing": "足りないファイル", "unexpected": "manifest に無いファイル", "digest": "全体の digest の不一致"}
        detail = ", ".join(
            "%s(%s)" % (kinds.get(m["kind"], m["kind"]), m.get("name") or "-") for m in result["mismatches"]
        )
        fail("dataset が manifest と一致しないため、学習を始めません: " + detail)


# {"責務":{"expand_night_preset":"学習の要求の preset が「夜間コードレビュー」の組なら、night_review.expand_preset で要求に展開する（U980）"},
#  "処理":["preset が無い（None）なら要求をそのまま返す（従来どおり）","night_review を読み、expand_preset で展開する","night_review.NightReviewError は入力の誤り（InputError）にする"],
#  "引数":{"req":"学習の要求（preset・time_window・resource_modes・goal を読む）"},
#  "戻り値":{"req":"展開後の要求（preset が無い時は req そのもの）"},
#  "エラー":{"InputError":"組の名前が未知、または時間枠・資源の区分の値が誤り"},
#  "副作用":{"ファイル":"書かない","外部":"resource_modes を省いた時だけ hardware.detect を呼ぶ"}}
def expand_night_preset(req):
    if not isinstance(req, dict) or req.get("review_preset") is None:
        return req
    import night_review  # 循環の読込みを避けるため、組を選んだ時だけ読む
    try:
        return night_review.expand_preset(req)
    except night_review.NightReviewError as e:
        fail(str(e))


# {"責務":{"apply_rule":"学習の要求に rule（学習規則の名前）があり recipe が無い時、規則の settings を既定にした recipe を作って要求に入れる（U1411）"},
#  "処理":["要求が辞書でない・rule が無い・recipe が既にある時は、要求をそのまま返す（従来どおり）","rule が文字列でなければ入力の誤りにする","presets.RULES から規則を探す（無ければ入力の誤り）","規則の settings を既定にし、要求に同じ鍵の値があれば上書きする（明示の値が勝つ）","id を rule: に規則の id を付けたものにした recipe を要求に足す（他の鍵は変えない）"],
#  "引数":{"req":"学習の要求（辞書。rule・steps・lr などを読む）"},
#  "戻り値":{"req":"recipe を足した要求。rule が無い・recipe がある時は req そのもの"},
#  "エラー":{"InputError":"rule が文字列でない時・RULES に無い名前の時"},
#  "副作用":{"ファイル":"書かない"}}
def apply_rule(req):
    if not isinstance(req, dict) or "rule" not in req or "recipe" in req:
        return req  # recipe を優先し、rule は無視する（従来の動作を変えない）
    name = req["rule"]
    if not isinstance(name, str):
        fail("rule は文字列で指定してください")
    rule = presets._find(presets.RULES, name)  # 未知の名前は InputError
    settings_part = dict(rule["settings"])
    for key in settings_part:
        if key in req:  # 明示の値は規則より優先する
            settings_part[key] = req[key]
    recipe = {"id": "rule:" + rule["id"], "settings": settings_part}
    return {**req, "recipe": recipe}


# {"責務":{"apply_checkpoint_retention":"定期保存の直後に checkpoint_retention.plan_retention で保存計画を立て、件数と削除の結果を報告する。checkpoint_retention_apply が真の時だけ削除対象を消す（Z221）"},
#  "処理":["保存先の世代ファイルを一覧にし、{name, step, bytes} の列を作る","checkpoint_max_count・checkpoint_max_total_bytes が 0 なら、全部が収まる値（件数は個数+1、容量は合計+1）に置き換える（plan_retention は 1 以上の int を要求するため）","plan_retention で残す・消す を決め、emit で件数を報告する（applied は削除の設定）","設定が偽なら削除せずに計画を返す","設定が真なら、最新の世代を除いて削除対象を消す。保存先の直下の世代ファイルだけを消す","消せない時は例外にせず、checkpoint_warning を出して続ける"],
#  "引数":{"out_dir":"保存先（直下の世代ファイルだけを対象にする）","cfg":"学習の設定（checkpoint_max_count・checkpoint_max_total_bytes・checkpoint_retention_apply を読む）","emit":"進捗を出す関数 emit(name, data)"},
#  "戻り値":{"plan":"plan_retention の結果 {keep: [名前], delete: [名前]}。世代が一つも無い時は None"},
#  "副作用":{"ファイル":"checkpoint_retention_apply が真の時だけ、削除対象の世代ファイルを消す","出力":"checkpoint_retention（keep・delete の件数と applied）を emit する"},
#  "エラー":"plan_retention の ValueError は設定の検査で先に弾いているため、ここでは握りつぶさない。削除の OSError は警告にして学習を止めない",
#  "補足":["最新の世代（今保存した世代を含む）は、設定によらず消さない","保存先の外を指すリンクや、世代の名前に合わない実体は消さない"]}
def apply_checkpoint_retention(out_dir, cfg, emit):
    gens = checkpoint_retention.list_generations(out_dir)
    if not gens:
        return None
    items = [{"name": os.path.basename(path), "step": step, "bytes": size} for step, path, size, _ in gens]
    total = sum(i["bytes"] for i in items)
    # 0 は上限なし。plan_retention は 1 以上の int を要求するため、全部が収まる値にして無効化する
    max_count = cfg.get("checkpoint_max_count") or len(items) + 1
    max_bytes = cfg.get("checkpoint_max_total_bytes") or total + 1
    plan = checkpoint_retention.plan_retention(items, max_count, max_bytes)
    apply = cfg.get("checkpoint_retention_apply") is True  # 省略は偽（削除しない）
    emit("checkpoint_retention", {"keep": len(plan["keep"]), "delete": len(plan["delete"]), "applied": apply})
    if not apply:
        return plan

    newest = max(items, key=lambda i: i["step"])["name"]  # 今保存した世代は必ず最新。消さない
    known = {i["name"] for i in items}
    root = os.path.realpath(out_dir)
    for name in plan["delete"]:
        if name == newest or name not in known:
            continue
        path = os.path.join(out_dir, name)
        if os.path.dirname(os.path.realpath(path)) != root:  # 保存先の外を指すものは消さない
            continue
        try:
            os.remove(path)
        except OSError as e:
            emit("checkpoint_warning", {"message": f"世代 {name} を消せませんでした（{e}）"})  # 学習は止めない
    return plan


# {"責務":{"train":"テキストから言語モデルを学習し、成果物のフォルダ（設定・重み・学習の記録）を作る。停止要求（U482）を受けられるよう、実行中の登録を前後に行う"},
#  "処理":["out_dir を実行中として登録する（同じ out_dir が実行中なら入力の誤り）","本体 _train_body を呼ぶ","終わったら（失敗でも）登録を外す"],
#  "引数":{"req":"入力（dataset・out_dir と設定）"},"戻り値":{"result":"学習の結果（検証の損失と複雑さを含む）。停止した時は stopped: true"},
#  "エラー":{"InputError":"dataset_manifest が指定され、入力が一致しない時（U558）。rule が未知の時（U1411）"}}
def train(req):
    req = apply_graph_to_request(req)  # 任意の graph（ノードグラフ）を構造の設定へ写す（N203）。graph が無ければ従来どおり
    req = expand_night_preset(req)  # 夜間コードレビューの組（U980）。preset が無ければ要求はそのまま
    req = apply_rule(req)  # 学習規則（rule）を recipe にする（U1411）。rule が無ければ従来どおり
    check_dataset_manifest(req)  # 学習の前に manifest を検証する（U558）。不一致なら登録も学習もしない
    key = stop_key(req.get("out_dir")) if isinstance(req, dict) else None
    ev = threading.Event()
    if key is not None:
        with STOP_LOCK:
            if key in ACTIVE_RUNS:
                fail("同じ out_dir の学習が実行中です")
            ACTIVE_RUNS[key] = ev
    try:
        return _train_body(req, ev)
    finally:
        if key is not None:
            with STOP_LOCK:
                ACTIVE_RUNS.pop(key, None)


# {"責務":{"make_thick_hook":"学習の要求に thick_validation が明示された時だけ、save_periodic_checkpoint へ渡す分厚い検証の関数を作る（U582）"},
#  "処理":["要求に thick_validation が無い（None）なら None を返し、従来と同じ動きにする","thick_validation.check_config で設定を学習の前に検査する（不正は INVALID_INPUT）","検証の損失と、曲線の最後の学習の損失から thick_validate を呼ぶ関数を返す","生成は評価の状態で固定の種により _sample_ids（温度 0 ではなく 0.8）で行い、終わったら学習の状態へ戻す"],
#  "引数":{"req":"学習の要求（thick_validation を読む）","model":"学習中のモデル","merges":"統合の規則","cfg":"検査済みの学習設定（context・pre_tokenizer）","device":"計算の装置","curve":"学習の損失の曲線（最後の損失を学習の損失に使う）"},
#  "戻り値":"thick(step, valid_loss) -> 報告の辞書（損失が足りない時は None）、または None",
#  "副作用":"生成の間だけモデルを評価の状態にする",
#  "エラー":"設定の誤りは InputError",
#  "補足":["最良の判定・早期停止への組み込みは設計書の範囲外で、ここでは報告と警告だけ"]}
def make_thick_hook(req, model, merges, cfg, device, curve):
    raw = req.get("thick_validation")
    if raw is None:
        return None
    import thick_validation
    tcfg = thick_validation.check_config(raw)  # 学習を始める前に誤りを知らせる

    # {"責務":{"generate":"固定の種でプロンプトの続きを文字列にする"},"引数":{"prompt":"文頭","seed":"種","n":"長さ"},"戻り値":"続きの文字列"}
    def generate(prompt, seed, n):
        ids = encode_bpe(torch.tensor(list(prompt.encode("utf-8")), dtype=torch.long), merges, cfg.get("pre_tokenizer", "none")).tolist()
        if not ids:
            return ""
        gen = torch.Generator().manual_seed(seed)
        new = list(_sample_ids(model, ids, cfg["context"], n, 0.8, gen, device))
        return decode_bpe(new, merges).decode("utf-8", errors="replace")

    # {"責務":{"thick"},"引数":{"step":"反復","valid_loss":"検証の損失"},"戻り値":"報告の辞書。学習の損失が無い時は None"}
    def thick(step, valid_loss):
        if not curve or not isinstance(curve[-1].get("loss"), (int, float)) or valid_loss is None:
            return None
        set_eval_mode(model)
        try:
            return thick_validation.thick_validate(tcfg, curve[-1]["loss"], valid_loss, generate)
        finally:
            model.train()  # evaluate_loss と同じく、学習の状態へ戻す
    return thick


# {"責務":{"read_headroom_decision":"今の時刻と空きコア・空き RAM を読み、余力判定（headroom.decide_headroom）の結果を返す（U661）"},
#  "処理":["コア数は os.cpu_count、他の作業のコア数相当は 1 分平均の負荷から自分の分を除かずに近似する","空き RAM は /proc/meminfo の MemAvailable と MemTotal（読めなければ 0 で取れない扱い）","時刻と曜日はローカルの現在時刻","decide_headroom に渡す"],
#  "引数":{"cfg":"学習設定（idle_*・busy_threads・max_parallel は要求から読む）"},"戻り値":{"decision":"decide_headroom の結果の辞書"},
#  "エラー":{"ValueError":"busy_threads・max_parallel の誤り","IdleWindowError":"窓の誤り"},
#  "補足":"試験では trainer.read_headroom_decision を差し替えて判定を固定する。値が取れない時は安全側（変えない）に倒す"}
def read_headroom_decision(cfg):
    now = time.localtime()
    cores = os.cpu_count() or 0
    try:
        busy = os.getloadavg()[0]
    except (OSError, AttributeError):  # 負荷が取れない環境では、取れない扱いにする
        busy = 0.0
    free_ram, total_ram = 0, 0
    try:
        with open("/proc/meminfo", "r", encoding="ascii") as f:
            info = {line.split(":")[0]: int(line.split()[1]) * 1024 for line in f if ":" in line}
        free_ram, total_ram = info.get("MemAvailable", 0), info.get("MemTotal", 0)
    except (OSError, ValueError, IndexError):
        pass
    return headroom.decide_headroom(cfg, now.tm_hour * 60 + now.tm_min, cores=cores, busy_cores=busy,
                                    free_ram_bytes=free_ram, total_ram_bytes=total_ram, weekday=now.tm_wday)


# {"責務":{"headroom_options":"要求から余力判定の有効・間隔・判定用の設定を取り出す（U661）"},
#  "処理":["headroom_enabled が真でなければ None（従来どおり何もしない）","headroom_every は 1 以上の整数（既定 HEADROOM_EVERY）","判定用の設定は cfg に idle_*・busy_threads・max_parallel を要求から重ねたもの"],
#  "引数":{"req":"学習の要求","cfg":"学習設定"},"戻り値":{"opts":"every と cfg を持つ辞書。無効なら None"},"エラー":{"InputError":"headroom_every が 1 以上の整数でない時"}}
def headroom_options(req, cfg):
    if req.get("headroom_enabled") is not True:
        return None
    every = req.get("headroom_every", HEADROOM_EVERY)
    if not is_int(every) or every < 1:
        fail("headroom_every は 1 以上の整数で指定してください")
    hcfg = dict(cfg)
    for key in ("idle_enabled", "idle_window_start", "idle_window_end", "idle_schedule", "busy_threads", "max_parallel"):
        if key in req:
            hcfg[key] = req[key]
    return {"every": every, "cfg": hcfg}


# {"責務":{"read_window_clock":"時間枠の判定に使う今の時刻（0 時からの分と曜日）を返す（U930）"},
#  "処理":["time.localtime で今の時刻を読む","0 時からの分と曜日（0=月曜）を返す"],
#  "戻り値":{"now_minutes":"0 時からの分","weekday":"曜日（0=月曜）"},
#  "補足":"試験では差し替えて、枠の中と外を固定する"}
def read_window_clock():
    now = time.localtime()
    return now.tm_hour * 60 + now.tm_min, now.tm_wday


# {"責務":{"window_options":"要求の time_window から、時間枠の判定に使う設定を作る（U930）"},
#  "処理":["time_window が無ければ None（従来どおり何もしない）","start・end は HH:MM の文字列で必須","weekdays（任意）は 0（月曜）〜 6（日曜）の整数の空でない配列。あれば idle_schedule（曜日ごとの枠）、無ければ idle_window_start・end を使う","形式を headroom.window_state で検査し、誤りは InputError にする","checkpoint_every が 1 以上でなければ InputError（枠の境界で保存して止めるため）"],
#  "引数":{"req":"学習の要求（time_window を読む）","cfg":"学習設定（checkpoint_every を読む）"},
#  "戻り値":{"opts":"判定用の idle_* を持つ cfg を入れた辞書。無ければ None"},
#  "エラー":{"InputError":"time_window の形式の誤り、または checkpoint_every が 1 未満の時"},
#  "補足":"判定の規則は time_split.decide_slice のまま。曜日は idle_schedule と同じく 0=月曜"}
def window_options(req, cfg):
    tw = req.get("time_window")
    if tw is None:
        return None
    if not isinstance(tw, dict):
        fail("time_window は {start, end, weekdays} の辞書で指定してください")
    start, end = tw.get("start"), tw.get("end")
    if not isinstance(start, str) or not isinstance(end, str):
        fail("time_window の start・end は HH:MM の文字列で指定してください")
    wcfg = {"idle_enabled": True}
    weekdays = tw.get("weekdays")
    if weekdays is None:
        wcfg.update(idle_window_start=start, idle_window_end=end)
    else:
        if not isinstance(weekdays, list) or not weekdays or any(not is_int(d) or not 0 <= d <= 6 for d in weekdays):
            fail("time_window の weekdays は 0（月曜）〜 6（日曜）の整数の空でない配列で指定してください")
        wcfg["idle_schedule"] = [{"days": list(weekdays), "start": start, "end": end}]
    try:
        headroom.window_state(wcfg, 0, 0)  # 形式の検査（HH:MM の誤りなどは IdleWindowError）
    except idle_window.IdleWindowError as e:
        fail(f"time_window が正しくありません: {e}")
    if not is_int(cfg["checkpoint_every"]) or cfg["checkpoint_every"] < 1:
        fail("time_window を使う時は checkpoint_every を 1 以上にしてください（枠の境界で保存して止めるため）")
    return {"cfg": wcfg}


# {"責務":{"tokenizer_json_bytes":"統合の規則から tokenizer.json の中身を作る（成果物の保存と、再配分の周期（U920）の一時成果物で共有する）"},
#  "引数":{"merges":"統合の規則"},"戻り値":{"data":"UTF-8 の JSON のバイト列"}}
def tokenizer_json_bytes(merges):
    return json.dumps({"format": "open-llm-learner.tokenizer", "format_version": 1,
                       "type": "bpe" if merges else "byte", "pre": PRE_TOKENIZER if merges else "none",
                       "merges": merges}, ensure_ascii=False, indent=2).encode("utf-8")


# {"責務":{"recycle_options":"要求の recycle（再配分の周期を学習ループから呼ぶ設定。U920）を学習の開始前に検査して取り出す"},
#  "処理":["recycle が無ければ None（従来と同じ動き）","辞書で、every・budget 以外のキーが無いか見る","every が 1 以上の整数か見る","周期の入力の雛形を作り、recycle_cycle 操作と同じ検査（recycle.check_cycle_req）にかける","LoRA の学習は重みの書き出しが違うので拒否する"],
#  "引数":{"req":"学習の要求","cfg":"検査済みの学習設定（seed・lora_rank）"},
#  "戻り値":{"opts":"every と cycle（周期の入力の雛形。model_dir・out_dir は呼ぶ時に入れる）を持つ辞書。無効なら None"},
#  "エラー":{"InputError":"recycle の形・every・周期の入力が不正な時"},
#  "補足":["署名（arch_signature）には含めない。recycle が有効な学習の再開では、保存済みの step の周期は再実行せず、続きの every の倍数の反復から呼ぶ"]}
def recycle_options(req, cfg):
    spec = req.get("recycle")
    if spec is None:
        return None
    import recycle  # 循環の読込みを避けるため、使う時に読む
    if not isinstance(spec, dict):
        fail("recycle は every と budget を持つ辞書で指定してください")
    unknown = sorted(set(spec) - {"every", "budget"})
    if unknown:
        fail(f"recycle に未知のキーがあります: {', '.join(unknown)}")
    every = spec.get("every")
    if not is_int(every) or every < 1:
        fail("recycle.every は 1 以上の整数で指定してください")
    if cfg["lora_rank"] > 0:
        fail("recycle は LoRA の学習では使えません")
    cycle = {"dataset": req.get("dataset"), "seed": cfg["seed"], "budget": spec.get("budget")}
    if req.get("dataset_kinds") is not None:
        cycle["dataset_kinds"] = req["dataset_kinds"]
    try:
        recycle.check_cycle_req(cycle)  # recycle_cycle 操作（run_cycle）と同じ検査
    except InputError:
        raise
    except ValueError as e:
        fail(str(e))
    return {"every": every, "cycle": cycle}


# {"責務":{"run_recycle_cycle":"学習の途中のモデルを一時の成果物に書き、recycle.run_cycle を一回まわす（U920）。学習の状態には触れず、失敗しても例外にせず記録の辞書にする"},
#  "処理":["torch と random の乱数の状態を控える","out_dir の下の作業フォルダにモデルを config.json・model.pt・tokenizer.json として書く","run_cycle を呼ぶ","例外は握りつぶさず、型と理由を記録に入れる","作業フォルダを消し、乱数の状態を戻す"],
#  "引数":{"opts":"recycle_options の戻り値","step":"今の反復","out_dir":"学習の out_dir","model":"学習中のモデル（読むだけ）","meta":"config.json に書く辞書","tok_bytes":"tokenizer.json の中身","device":"計算の装置"},
#  "戻り値":{"record":"step と ok を持つ辞書。成功なら verdict・reason・reinit_channels、失敗なら error・reason"},
#  "副作用":{"ファイル":"作業フォルダを作って必ず消す。accept の派生も残さない","乱数":"呼ぶ前後で torch・random の状態を同じにし、学習の結果を変えない"}}
def run_recycle_cycle(opts, step, out_dir, model, meta, tok_bytes, device):
    import recycle
    import shutil
    torch_state, py_state = torch.get_rng_state(), random.getstate()
    work = os.path.join(out_dir, f"recycle_work_{step}")
    record = {"step": step}
    try:
        src, dst = os.path.join(work, "src"), os.path.join(work, "dst")
        os.makedirs(src, exist_ok=True)
        weights = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        atomic_io.atomic_save_model_pair(src, weights, meta, extra=[("tokenizer.json", tok_bytes)])
        result = recycle.run_cycle({**opts["cycle"], "model_dir": src, "out_dir": dst, "device": str(device.type)})
        record.update({"ok": True, "verdict": result["verdict"], "reason": result["reason"],
                       "reinit_channels": result["reinit_channels"]})
    except Exception as e:  # 周期の失敗は学習を止めない。握りつぶさず、理由を記録に残す
        record.update({"ok": False, "error": type(e).__name__, "reason": str(e)})
    finally:
        shutil.rmtree(work, ignore_errors=True)
        torch.set_rng_state(torch_state)
        random.setstate(py_state)
    return record


# {"責務":{"_train_body":"学習の本体。毎反復の終わりに停止の印を確かめ、あれば直近のチェックポイントを保存して stopped: true で正常終了する"},
#  "引数":{"req":"入力（dataset・out_dir と設定）","stop_event":"停止の印（threading.Event）"},"戻り値":{"result":"学習の結果"}}
def _train_body(req, stop_event):
    started = time.monotonic()
    cfg = settings(req)
    # 要求に vram_gb（上限）がある時だけ見積もりを作り、上限を超えるなら学習を始めず ValueError で止める（Z224）
    vram_estimate = vram_limit_gate.estimate_vram_gb(cfg) if isinstance(req, dict) and req.get("vram_gb") is not None else None
    vram_limit_gate.check_vram_limit(req, vram_estimate)
    hopts = headroom_options(req, cfg)  # 余力判定（U661）。無効（既定）なら None で、従来と同じ動き
    wopts = window_options(req, cfg)  # 時間枠（U930）。time_window が無ければ None で、従来と同じ動き
    ropts = recycle_options(req, cfg)  # 再配分の周期（U920）。明示した時だけ。不正は学習の開始前に InputError
    recycle_log = []  # 周期ごとの記録。ropts が None の時は空のまま（成果物・結果は従来と同じ）
    try:  # 要求の cpu_percent と priority があれば、スレッド数と nice 値を決める（W03）。指定が無ければ cfg のまま
        budgeted, budget_warnings = resources.budget_cfg(cfg, req, os.cpu_count() or 1)
    except ValueError as e:
        fail(str(e))
    limit_cfg = budgeted
    if hopts is not None:
        limit_cfg = resources.apply_headroom_to_cfg(budgeted, read_headroom_decision(hopts["cfg"]))  # 開始時に 1 回だけ重ねる（以降は走行中の判定が更新する）
    limits = resources.apply_limits(limit_cfg)  # スレッド数と優先度（U400）。失敗は警告に残して続ける
    limits["warnings"] = budget_warnings + limits["warnings"]  # 権限の不足など、W03 の警告を前に足す
    ok, reason = resources.check_ram_limit(cfg, hardware.detect())
    if not ok:
        fail(reason)
    if not req.get("skip_hardware_check", False):  # 機器判定（U398）。明示的に skip_hardware_check を true にした時だけ通す
        ok, reason = hardware.check_fits(cfg, hardware.detect())
        if not ok:
            fail(reason)
    catalog = catalog_match(cfg.get("recipe_id"), cfg["arch"])  # 公式カタログの言語モデルなら、版を成果物に残す
    contract = check_contract(req)
    dataset, out_dir = need_str(req, "dataset"), need_str(req, "out_dir")
    torch.manual_seed(cfg["seed"])
    random.seed(cfg["seed"])
    gen = torch.Generator().manual_seed(cfg["seed"])
    device = pick_device(cfg["device"])
    parallel = apply_parallel_setting(limit_cfg, req)  # 並列数（U931）。指定が無ければ None で、従来と同じ動き
    if parallel is not None:
        limits["parallel_applied"] = parallel
    raw = load_tokens(dataset, dataset_kinds(req), parallel)
    raw_train, raw_valid = split(raw, cfg["valid_fraction"], cfg["context"])
    # 統合の規則は学習用の部分だけから決める（検証用の情報を使わないため）
    cfg["pre_tokenizer"] = PRE_TOKENIZER  # 新しい成果物は GPT-2 形式の区切りで統合する（古い成果物は none のまま）
    merges = learn_merges(raw_train[:BPE_SAMPLE_BYTES].tolist(), cfg["vocab_merges"], PRE_TOKENIZER)
    if len(merges) != cfg["vocab_merges"]:
        fail(f"学習データから統合の規則を {cfg['vocab_merges']} 個作れません（vocab_merges を小さくするか、データを増やしてください）")
    train_tokens = encode_bpe(raw_train, merges, PRE_TOKENIZER)
    valid_tokens = encode_bpe(raw_valid, merges, PRE_TOKENIZER)
    if len(train_tokens) <= cfg["context"] + 1:
        fail("学習データが短すぎます（統合の後で context より長いデータにしてください）")
    if len(valid_tokens) <= cfg["context"] + 1:
        fail("検証データが短すぎます（valid_fraction を大きくするか、データを増やしてください）")
    train_tokens = train_tokens.to(device)
    model = make_model(cfg).to(device)
    if req.get("init_model_dir") is not None:
        load_initial_weights(model, need_str(req, "init_model_dir"), cfg, device)
    if cfg["lora_rank"] > 0:
        apply_lora(model, cfg["lora_rank"], cfg["lora_target"])
    n_params = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    emit("model", {"arch": cfg["arch"], "parameters": n_params, "device": str(device)})
    opt = make_optimizer([p for p in model.parameters() if p.requires_grad], cfg)
    curve = []
    start = 1
    os.makedirs(out_dir, exist_ok=True)
    ckpt_path = os.path.join(out_dir, "checkpoint.pt")
    capacity_hook = None  # 退避の接続（U481）。spill_dir を指定した時だけ有効
    applied = []
    if req.get("spill_dir"):
        import spill
        w_owner = spill.owner_of(out_dir)  # 同じ学習の印。異常終了で残った古い退避だけを掃除する（U722）
        w_run = uuid.uuid4().hex[:8]
        spill.cleanup_stale(req["spill_dir"], w_owner, w_run)
        capacity_hook = spill.CapacityHook({k: req[k] for k in ("spill_dir", "spill_limit_bytes") if k in req}, out_dir,
                                           run_id=f"{w_owner}-{w_run}")
        try:  # 退避の順を適用する（U503）。要るのに行えない時は SpillError で学習を始めない
            parts = spill.spill_parts(cfg)
            applied = spill.apply_order(capacity_hook, spill.plan_for_cfg(cfg), parts, weights_ok=bool(req.get("weights_offload", False)))
        except spill.SpillError as e:
            fail(str(e))
        if applied:
            emit("spill_plan", {"order": applied, "spill_bytes": capacity_hook.plan["spill_bytes"]})
    import optim_offload  # 最適化の状態の層ごとの退避（U602）。optim_offload: true の時だけ使う（既定は退避しない）
    offloader = optim_offload.make_offloader(bool(req.get("optim_offload", False)), capacity_hook, applied, model, opt)
    import weights_offload  # 重み・勾配の退避（U722）。weights_offload: true の時だけ使う（既定は退避しない）
    try:
        w_offloader = weights_offload.make_weights_offloader(bool(req.get("weights_offload", False)), capacity_hook, model)
    except weights_offload.WeightsOffloadError as e:
        fail(str(e))
    sig = arch_signature(cfg, len(train_tokens))
    import data_offload  # 学習データの退避（U841）。spill_data: true の時だけ使う（既定は退避しない）
    try:
        train_tokens = data_offload.make_data_store(bool(req.get("spill_data", False)), capacity_hook, train_tokens)
    except data_offload.DataOffloadError as e:
        fail(str(e))
    early_saved = None
    if not cfg["resume"] and os.path.exists(ckpt_path):
        # 新しく学習する時は、前の学習の途中の状態を残さない（後で再開した時に混ざらないように）
        os.remove(ckpt_path)
    if not cfg["resume"]:
        checkpoint_retention.remove_generations(out_dir)  # 前の学習の世代ファイルも残さない（自分の名前のものだけ）
    thick_hook = make_thick_hook(req, model, merges, cfg, device, curve)  # 分厚い検証（U582）。明示した時だけ。既定は None
    ckpt_losses, ckpt_warnings = {}, []  # 世代ごとの損失（最良の判定用）と、保持上限の警告（U441）
    if cfg["resume"] and not os.path.exists(ckpt_path):
        emit("resume", {"from_step": 0, "steps": cfg["steps"], "note": "チェックポイントが無いため、最初から学習します"})
    if cfg["resume"] and os.path.exists(ckpt_path):
        ckpt = torch.load(ckpt_path, map_location=device, weights_only=True)
        # 再開の直前に状態を検査する（W07）。現在の保存形式の版は 1 で、不正なら再開を拒否して理由を返す
        state_check = resume_state_check.check_resume_state(
            {"version": resume_state_check.SUPPORTED_VERSION, "step": ckpt.get("step"),
             "arch": cfg["arch"], "checkpoint": os.path.basename(ckpt_path)})
        if not state_check["ok"]:
            fail("再開を拒否しました: " + "、".join(state_check["errors"]))
        if ckpt.get("signature") != sig:
            fail("チェックポイントの構造（arch・次元・層・頭・文脈・データの大きさ）が、今の設定と違います")
        if ckpt["step"] > cfg["steps"]:
            fail(f"steps は、チェックポイントの step（{ckpt['step']}）以上にしてください")
        model.load_state_dict(remap_legacy_state(ckpt["model"]))
        opt.load_state_dict(ckpt["optim"])
        gen.set_state(ckpt["gen_state"])
        torch.set_rng_state(ckpt["cpu_rng"])
        curve = ckpt["curve"]
        early_saved = ckpt.get("early")  # 早期終了の状態（U298）。古い保存には無いので、無ければ初めから数える
        start = ckpt["step"] + 1
        emit("resume", {"from_step": ckpt["step"], "steps": cfg["steps"]})
    # 早期終了（U293）: 検証の損失を eval_every 反復ごとに測り、patience 回続けて改善しなければ止める。最良の重みを残す
    best_loss, best_state, best_step, bad, stopped_step = float("inf"), None, None, 0, None
    if early_saved:  # 再開した時は、保存された早期終了の状態を引き継ぐ
        best_loss, best_step, bad = early_saved["best_loss"], early_saved["best_step"], early_saved["bad"]
        best_state = early_saved["best_state"]
    modes = make_resource_modes(req, cfg)  # 資源の設定（U450）。req に resource_modes が無ければ None（今と同じ動き）
    live_seen = resource_modes.live_version()  # 学習の開始前に発行された値は読まない（U831）
    loop_started = time.monotonic()  # 1 ステップの秒の見積もり（時間枠の判定、U930）に使う
    for step in range(start, cfg["steps"] + 1):
        if gate_should_pause(cfg, read_gate_hour()):
            # 時間帯の外（U3801）。直前までの状態を保存してから、きれいに止める
            save_checkpoint(ckpt_path, model, opt, step - 1, curve, gen, sig,
                            early={"best_loss": best_loss, "best_step": best_step, "bad": bad, "best_state": best_state})
            emit("paused_by_gate", {"step": step - 1, "steps": cfg["steps"], "reason": "outside_window"})
            return {"out_dir": out_dir, "arch": cfg["arch"], "steps": cfg["steps"], "paused": True,
                    "paused_by_gate": True, "paused_step": step - 1, "checkpoint": ckpt_path, "limits": limits,
                    "reason": "outside_window"}  # 止まった理由（W42）。時間帯の外
        if w_offloader is not None:
            try:
                w_offloader.restore()  # 反復の最初に、退避した重み・勾配を戻す（U722）
            except weights_offload.WeightsOffloadError as e:
                fail(str(e))
        for group in opt.param_groups:
            group["lr"] = lr_at(cfg, step)
        opt.zero_grad(set_to_none=True)
        for _ in range(cfg["grad_accum"]):  # 小さなバッチを積んで、実効のバッチを大きくする
            if isinstance(train_tokens, data_offload.DataStore):  # 退避した学習データは、必要な区間だけ読み戻す（U841）
                try:
                    x, y = data_offload.batch_from_store(train_tokens, cfg["context"], cfg["batch_size"], gen)
                except data_offload.DataOffloadError as e:
                    fail(str(e))
            else:
                x, y = batch(train_tokens, cfg["context"], cfg["batch_size"], gen)
            with torch.autocast(device_type=device.type, dtype=torch.bfloat16, enabled=cfg["precision"] == "bf16"):
                logits = model(x.to(device))
            logits = logits.float()  # 損失は fp32 で計算し、bf16 の丸めで損失が狂うのを防ぐ
            ls = float(cfg.get("label_smoothing", 0.0))
            if ls > 0:  # 0 の時は従来と同じ呼び出しにする
                loss = F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.to(device).reshape(-1), label_smoothing=ls)
            else:
                loss = F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.to(device).reshape(-1))
            loss = moe.with_aux(model, loss)  # MoE の負荷偏り損失を足す。aux_coef=0 や MoE 以外は変わらない（U581）
            if not math.isfinite(loss.item()):
                fail(f"損失が有限になりません（step {step}）。lr を下げてください")
            (loss / cfg["grad_accum"]).backward()  # 積んだ分を平均にする
        clip = float(cfg.get("grad_clip", 1.0))
        if clip > 0:  # 0 は切り詰めない
            torch.nn.utils.clip_grad_norm_(model.parameters(), clip)
        if offloader is not None:
            offloader.restore()  # 更新の前に、退避した状態を戻す（U602）
        opt.step()
        if step % cfg["log_every"] == 0 or step == cfg["steps"]:
            curve.append({"step": step, "loss": round(loss.item(), 6)})
            elapsed = time.monotonic() - started
            done_steps = step - start + 1
            tokens_done = done_steps * cfg["batch_size"] * cfg["grad_accum"] * cfg["context"]
            progress_data = {"step": step, "steps": cfg["steps"], "loss": round(loss.item(), 6),
                             "elapsed_seconds": round(elapsed, 3),
                             "tokens_per_second": round(tokens_done / max(elapsed, 1e-9), 1),
                             "eta_seconds": eta_seconds(elapsed, done_steps, cfg["steps"] - start + 1)}
            emit("progress", progress_data)
            append_progress_log(out_dir, progress_data)  # 進みを成果物のフォルダに残す（U1322）。標準出力は変えない
        # 早期終了の判定を先に済ませてから保存する。保存時の状態に同じ反復の評価を含めるため（U298）
        if cfg["patience"] and step % cfg["eval_every"] == 0:
            now = evaluate_loss(model, valid_tokens, cfg["context"], cfg["batch_size"], device)
            if now < best_loss - 1e-9:
                best_loss, best_step, bad = now, step, 0
                best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
            else:
                bad += 1
                if bad >= cfg["patience"]:
                    stopped_step = step
                    break
        if wopts is not None and cfg["checkpoint_every"] and step % cfg["checkpoint_every"] == 0 and step < cfg["steps"]:
            # 時間枠の境界（U930）。枠の外、または枠の終わりの手前なら保存して止める（失敗ではなく paused_by_window）。枠の中なら続ける
            now_min, wday = read_window_clock()
            sps = max((time.monotonic() - loop_started) / (step - start + 1), 1e-6)  # 走行の実測から 1 ステップの秒を見積もる
            wdec = time_split.decide_slice(wopts["cfg"], now_min, wday, steps_done=step, total_steps=cfg["steps"],
                                           has_checkpoint=True, running=True, seconds_per_step=sps)
            if wdec["action"] in ("wait", "save_and_stop"):
                save_checkpoint(ckpt_path, model, opt, step, curve, gen, sig,
                                early={"best_loss": best_loss, "best_step": best_step, "bad": bad,
                                       "best_state": best_state})
                emit("paused_by_window", {"step": step, "steps": cfg["steps"], "reason": wdec["reason"]})
                return {"out_dir": out_dir, "arch": cfg["arch"], "steps": cfg["steps"], "paused": True,
                        "paused_by_window": True, "paused_step": step, "checkpoint": ckpt_path, "limits": limits}
        if cfg["checkpoint_every"] and step % cfg["checkpoint_every"] == 0 and step < cfg["steps"]:
            # 定期保存の最良は検証の損失で決める（U548）。patience で今の反復を測った時は再利用し、無い時だけ測る
            ckpt_valid = now if (cfg["patience"] and step % cfg["eval_every"] == 0) else evaluate_loss(
                model, valid_tokens, cfg["context"], cfg["batch_size"], device)
            save_periodic_checkpoint(out_dir, ckpt_path, cfg, ckpt_losses, ckpt_warnings, model, opt, step, curve, gen, sig,
                                     {"best_loss": best_loss, "best_step": best_step, "bad": bad, "best_state": best_state},
                                     hook=capacity_hook, valid_loss=ckpt_valid, thick=thick_hook,
                                     thick_best=req.get("thick_best") is True)
            if modes is not None:
                live_seen = reread_live_modes(modes, live_seen)  # 走行中の上限を、次の区間から適用する（U831）
        if modes is not None and step % GPU_POLL_EVERY == 0 and step < cfg["steps"]:
            modes.poll_gpu()  # 他の作業が GPU を使う間は pause_file を立てる。直後の判定が既存の一時停止へ流す
        if hopts is not None and step % hopts["every"] == 0 and step < cfg["steps"]:
            # 走行中の余力判定（U661）。停止・一時停止は停止要求と同じ経路に流し、throttle はスレッド数だけ更新する
            hdec = read_headroom_decision(hopts["cfg"])
            hnew = resources.apply_headroom_to_cfg(cfg, hdec)
            if hnew["headroom_action"] in ("pause", "stop"):
                emit("headroom", {"step": step, "action": hnew["headroom_action"], "reason": hnew["headroom_reason"]})
                stop_event.set()
            elif hnew.get("threads") and hnew["threads"] != limit_cfg.get("threads"):
                resources.apply_limits(dict(hnew, nice=0))  # 優先度は開始時に適用済み。スレッド数だけ更新する
                limit_cfg = hnew
        if ropts is not None and step % ropts["every"] == 0 and step < cfg["steps"]:
            # 再配分の周期（U920）。学習の状態は変えず、結果を記録に残すだけ。失敗しても学習は続ける
            meta_r = {"format": "open-llm-learner.language-model", "format_version": "1",
                      "tokenizer": "bpe" if merges else "byte", "vocab_size": VOCAB + len(merges), **cfg}
            rec = run_recycle_cycle(ropts, step, out_dir, model, meta_r, tokenizer_json_bytes(merges), device)
            recycle_log.append(rec)
            emit("recycle", rec)
        if step < cfg["steps"] and stop_event.is_set():
            # 停止要求（U482）。直近の状態を保存して正常終了する（resume: true で続きから再開できる）
            save_checkpoint(ckpt_path, model, opt, step, curve, gen, sig,
                            early={"best_loss": best_loss, "best_step": best_step, "bad": bad,
                                   "best_state": best_state})
            emit("stopped", {"step": step, "steps": cfg["steps"]})
            return {"out_dir": out_dir, "arch": cfg["arch"], "steps": cfg["steps"], "stopped": True,
                    "stopped_at_step": step, "paused": False, "checkpoint": ckpt_path, "limits": limits}
        if step < cfg["steps"] and resources.pause_requested(cfg["pause_file"]):
            # 一時停止の印がある。既存のチェックポイントに保存して戻る（印が消えたら resume で続きから再開する）
            save_checkpoint(ckpt_path, model, opt, step, curve, gen, sig,
                            early={"best_loss": best_loss, "best_step": best_step, "bad": bad,
                                   "best_state": best_state})
            emit("paused", {"step": step, "steps": cfg["steps"]})
            return {"out_dir": out_dir, "arch": cfg["arch"], "steps": cfg["steps"], "paused": True,
                    "paused_step": step, "checkpoint": ckpt_path, "limits": limits}
        if offloader is not None and step < cfg["steps"]:  # 保存が済んだ反復の最後に、apply_order の順で層ごとに退避する（U602）
            try:
                optim_offload.offload_by_order(offloader, applied)
            except optim_offload.OptimOffloadError as e:
                fail(str(e))
        if w_offloader is not None and step < cfg["steps"]:  # 保存が済んだ反復の最後に、重み・勾配を退避する（U722）
            try:
                w_offloader.offload()
            except weights_offload.WeightsOffloadError as e:
                fail(str(e))
    if cfg["patience"] and best_state is not None:
        model.load_state_dict(best_state)  # 早期終了の時も、途中で最良だった重みを成果物にする
    valid_loss = evaluate_loss(model, valid_tokens, cfg["context"], cfg["batch_size"], device)
    if not math.isfinite(valid_loss):
        fail("検証の損失が有限になりません。lr を下げてください")
    valid_ppl = safe_exp(valid_loss)  # 保存の前に確かめ、溢れる時は成果物を残さない
    if cfg["lora_rank"] > 0:
        model = merge_lora(model)  # 成果物は通常の重みにしてから書く（読み込み側を変えないため）
    tok_bytes = tokenizer_json_bytes(merges)
    meta = {"format": "open-llm-learner.language-model", "format_version": "1",
            "tokenizer": "bpe" if merges else "byte", "vocab_size": VOCAB + len(merges), **cfg,
            "recipe_catalog": catalog}
    if contract is not None:
        meta["dataset_contract"] = contract
    # tokenizer.json・model.pt・config.json を一組で置き換える（途中で止まっても新旧が混ざらない。U430）
    # 世代つきで保存する（U547）。model-<世代>.pt を先に書き、config.json の generation で組を指す。model.pt も同じ内容で書く
    atomic_io.atomic_save_model_pair(out_dir, model.state_dict(), meta, extra=[("tokenizer.json", tok_bytes)], generation=True)
    seconds = round(time.monotonic() - started, 3)
    log = {"curve": curve, "valid_loss": valid_loss, "torch": torch.__version__, "dataset_contract": contract,
           "dataset_files": dataset_listing(req.get("dataset", "")),
           "device": str(device), "seconds": seconds, "trainable_parameters": trainable,
           "steps_per_second": round(cfg["steps"] / seconds, 3) if seconds > 0 else None,
           "train_bytes": len(raw_train), "valid_bytes": len(raw_valid), "train_tokens": len(train_tokens),
           "parameters": n_params,
           "recipe_id": cfg.get("recipe_id"), "recipe_catalog": catalog}
    if ropts is not None:
        log["recycle"] = recycle_log  # 再配分の周期の記録（U920）。明示した時だけ残す
    with open(os.path.join(out_dir, "train_log.json"), "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    write_model_card(out_dir, meta, log)
    result = {"out_dir": out_dir, "arch": cfg["arch"], "parameters": n_params, "steps": cfg["steps"],
            "device": str(device), "final_train_loss": curve[-1]["loss"] if curve else None,
            "valid_loss": valid_loss, "valid_perplexity": valid_ppl, "torch": torch.__version__,
            "stopped_early": stopped_step is not None, "best_step": best_step, "stopped_step": stopped_step,
            "paused": False, "limits": limits, "checkpoint_warnings": ckpt_warnings}
    if ropts is not None:
        result["recycle"] = recycle_log
    return result


# {"責務":{"load_model":"成果物のフォルダから、設定と重みを読んで言語モデルを作る"},
#  "引数":{"model_dir":"成果物のフォルダ","device":"計算装置"},"戻り値":{"model":"重みを読んだモデル","cfg":"設定"}}
def load_model(model_dir, device, ids_ok=False):
    # 成果物の整合を先に確かめ、壊れた成果物は入力の誤り（INVALID_INPUT）として返す
    config_path, weights_path = os.path.join(model_dir, "config.json"), os.path.join(model_dir, "model.pt")
    sparse_path = os.path.join(model_dir, "sparse.pt")  # 枝刈りの疎な保存（U280）。密な model.pt が無い時だけ使う
    if not os.path.isfile(weights_path) and os.path.isfile(sparse_path):
        weights_path = sparse_path
    int8_path = os.path.join(model_dir, "model_int8.pt")  # int8 の保存（U269b）。密な model.pt も疎な保存も無い時だけ使う
    if not os.path.isfile(weights_path) and not os.path.isfile(sparse_path) and os.path.isfile(int8_path):
        weights_path = int8_path
    if not os.path.isfile(config_path) or not os.path.isfile(weights_path):
        fail("成果物のフォルダに config.json と model.pt がありません（train で作った out_dir を指定してください）")
    with open(config_path, encoding="utf-8") as f:
        cfg = json.load(f)
    # 統合の数が無い古い成果物はバイト語彙として扱う
    n_merges = cfg.get("vocab_merges", 0)
    ids_vocab = cfg.get("tokenizer") == "ids"  # HF の語彙を ID のまま持つ成果物は、語彙の大きさを config に従う（U305）
    if (cfg.get("format") != "open-llm-learner.language-model" or not is_int(n_merges) or n_merges < 0
            or (ids_vocab and not (is_int(cfg.get("vocab_size")) and cfg["vocab_size"] >= 2))
            or (not ids_vocab and cfg.get("vocab_size") != VOCAB + n_merges)):
        fail("config.json の形式が、この MOD の言語モデルの成果物と違います")
    cfg["vocab_merges"] = n_merges
    for key in ("arch", "d_model", "n_layer", "n_head", "context"):
        if key not in cfg:
            fail(f"config.json に {key} がありません")
    model = make_model(cfg)
    if os.path.basename(weights_path) == "sparse.pt":  # 疎な保存は読み戻して密な重みに組み直す
        import sparse_store
        state = sparse_store.load(weights_path)
    elif os.path.basename(weights_path) == "model_int8.pt":  # int8 の保存は fp32 に戻して計算する（U304）
        import int8_store
        state = int8_store.load(weights_path)
    else:
        state = torch.load(weights_path, map_location=device, weights_only=True)
    state = remap_legacy_state(state)
    try:
        model.load_state_dict(state)
    except RuntimeError:
        fail("model.pt の重みと config.json の構造が合いません（成果物が別の設定で作られた可能性があります）")
    return model.to(device).eval(), cfg, load_merges(model_dir, cfg, ids_ok)


# {"責務":{"_hf_tokenizer_for_prompt":"HF の語彙（tokenizer が ids）の成果物に、文字列の prompt を渡す時だけ、その tokenizer.json を読んで返す"},
#  "引数":{"req":"generate の入力（model_dir と prompt を見る）"},
#  "戻り値":"HFTokenizer、または None（文字列の prompt でない・ids の成果物でない時）",
#  "エラー":"config.json や tokenizer.json が読めない時は INVALID_INPUT"}
def _hf_tokenizer_for_prompt(req):
    import hf_tokenizer
    if "prompt" not in req or "prompt_ids" in req or not isinstance(req.get("model_dir"), str):
        return None
    cfg_path = os.path.join(req["model_dir"], "config.json")
    if not os.path.isfile(cfg_path):
        return None
    try:
        with open(cfg_path, encoding="utf-8") as f:
            cfg = json.load(f)
    except ValueError:
        fail("config.json が JSON として読めません")
    if not isinstance(cfg, dict) or cfg.get("tokenizer") != "ids":
        return None
    return hf_tokenizer.load(os.path.join(req["model_dir"], "tokenizer.json"))


# {"責務":{"generate":"成果物の言語モデルで、与えた文の続きを作る"},
#  "引数":{"req":"入力（model_dir・prompt・max_new_tokens・temperature・seed・device）"},"戻り値":{"result":"続きの文（生成した部分と全体）"}}
def generate(req):
    if "prompt_ids" in req:  # ID の生成は、続きの ID を返す（文字列には変換しない。U305）
        ids, _, prompt_len, max_new = _generate_core(req)
        return {"ids": ids, "continuation_ids": ids[prompt_len:], "new_tokens": max_new, "stopped": False}
    stops = stopping.check_stops(req.get("stop"))
    hf = _hf_tokenizer_for_prompt(req)  # HF の語彙の成果物に文字列の prompt を渡す時（U312）
    ids, merges, prompt_len, max_new = _generate_core(req, hf=hf)
    if hf is not None:
        head, cont = hf.decode(ids[:prompt_len]), hf.decode(ids[prompt_len:])
    else:
        cont = decode_bpe(ids[prompt_len:], merges).decode("utf-8", errors="replace")
        head = decode_bpe(ids[:prompt_len], merges).decode("utf-8", errors="replace")
    cut = stopping.cut_at_stop(cont, stops)  # 停止の文字列の手前までを続きとして返す
    body = cut["text"]
    if req.get("postprocess") is not None:  # 出力の補正（U291）。規則は postprocess と同じ辞書
        import postprocess
        fixed = postprocess.correct_output(body, req["postprocess"])
        body = fixed["text"]
    return {"text": head + body, "continuation": body,
            "new_tokens": max_new, "stopped": cut["stopped"]}


# {"責務":{"sampling_options":"生成の入力から top_k・top_p・repetition_penalty を取り出して検査する（U458）"},
#  "処理":["top_k（0 以上の整数。0 は使わない）・top_p（0 より大きく 1 以下。1 は使わない）・repetition_penalty（0 より大きく 10 以下。1 は使わない）を既定つきで読む","範囲外・型違い・非有限は INVALID_INPUT にする"],
#  "引数":{"req":"生成の入力"},"戻り値":"(top_k, top_p, repetition_penalty)。既定の組は従来と同じ出力になる",
#  "エラー":"範囲外は INVALID_INPUT"}
def sampling_options(req):
    top_k = req.get("top_k", 0)
    if not is_int(top_k) or top_k < 0:
        fail("top_k は 0 以上の整数にしてください（0 は使わない）")
    top_p = req.get("top_p", 1.0)
    if not is_number(top_p) or not math.isfinite(float(top_p)) or not (0.0 < top_p <= 1.0):
        fail("top_p は 0 より大きく 1 以下の数にしてください（1 は使わない）")
    penalty = req.get("repetition_penalty", 1.0)
    if not is_number(penalty) or not math.isfinite(float(penalty)) or not (0.0 < penalty <= 10.0):
        fail("repetition_penalty は 0 より大きく 10 以下の数にしてください（1 は使わない）")
    return top_k, float(top_p), float(penalty)


# {"責務":{"_filter_logits":"生成の値（logits）へ繰り返しの罰則・top_k・top_p を当てる（U458）"},
#  "処理":["repetition_penalty が 1 でなければ、履歴にある値の logit を、正なら割り負なら掛ける","top_k が 1 以上で語彙より小さければ、上位 k 個以外を -inf にする","top_p が 1 未満なら、確率の降順で累積が top_p に届くまでの値だけ残す（最上位は必ず残す）"],
#  "引数":{"logits":"1 次元の logits（fp32）","history":"履歴の値の列","top_k":"上位の個数（0 は使わない）","top_p":"累積確率の上限（1 は使わない）","penalty":"繰り返しの罰則（1 は使わない）"},
#  "戻り値":"絞った logits（元は書き換えない）"}
def _filter_logits(logits, history, top_k, top_p, penalty):
    if penalty != 1.0 and history:
        logits = logits.clone()
        idx = torch.tensor(sorted(set(history)), dtype=torch.long, device=logits.device)
        picked = logits[idx]
        logits[idx] = torch.where(picked > 0, picked / penalty, picked * penalty)
    if 0 < top_k < logits.shape[-1]:
        kth = torch.topk(logits, top_k).values[-1]
        logits = logits.masked_fill(logits < kth, float("-inf"))
    if top_p < 1.0:
        order = torch.argsort(logits, descending=True)
        probs = F.softmax(logits[order], dim=-1)
        before = torch.cumsum(probs, dim=-1) - probs  # その値より上位の確率の和
        drop = before >= top_p
        logits = logits.clone()
        logits[order[drop]] = float("-inf")
    return logits


# {"責務":{"_generate_core":"generate と stream の共通の準備。入力を検査し、モデルを読み、履歴を作って生成を行う"},
#  "処理":["入力（model_dir・prompt・max_new_tokens・temperature・seed・device）を検査する","モデルを読み、プロンプトを BPE で符号化する","_sample_ids で続きを生成し、履歴に足す"],
#  "引数":{"req":"generate と同じ入力","on_token":"トークンを一つ選ぶたびに（ids, prompt_len, merges）を受け取る関数（省略可）"},
#  "戻り値":"(ids, merges, prompt_len, max_new)。ids は生成後の全履歴",
#  "エラー":"入力の誤りは INVALID_INPUT"}
def _generate_core(req, on_token=None, hf=None):
    model_dir = need_str(req, "model_dir")
    by_ids = "prompt_ids" in req  # ID の入出力（U305）。文字列の代わりに語彙の ID を直接渡す
    prompt = None if by_ids else need_str(req, "prompt")
    max_new = req.get("max_new_tokens", 100)
    if not is_int(max_new) or not (1 <= max_new <= 4096):
        fail("max_new_tokens は 1 から 4096 の整数にしてください")
    temperature = req.get("temperature", 0.8)
    if not is_number(temperature):
        fail("temperature は 0 以上の有限な数にしてください")
    try:
        temperature = float(temperature)
    except OverflowError:
        fail("temperature は 0 以上の有限な数にしてください")
    if not math.isfinite(temperature) or temperature < 0:
        fail("temperature は 0 以上の有限な数にしてください")
    seed = req.get("seed", 0)
    if not is_int(seed) or not (0 <= seed <= MAX_SEED):
        fail(f"seed は 0 から {MAX_SEED} までの整数にしてください")
    top_k, top_p, penalty = sampling_options(req)
    device = pick_device(req.get("device", "auto"))
    model, cfg, merges = load_model(model_dir, device, ids_ok=by_ids or hf is not None)
    ctx = cfg["context"]
    gen = torch.Generator().manual_seed(seed)
    if hf is not None:  # 文字列の prompt を HF の語彙で ID にする（U312）
        prompt_ids = torch.tensor(hf.encode(prompt), dtype=torch.long)
        if len(prompt_ids) == 0 or len(prompt_ids) > ctx or \
                not bool(((prompt_ids >= 0) & (prompt_ids < cfg["vocab_size"])).all()):
            fail("prompt は、文脈以内で 1 以上の ID になる文字列にしてください")
    elif by_ids:
        raw = req["prompt_ids"]
        if not isinstance(raw, list) or not raw or len(raw) > ctx or \
                not all(is_int(v) and 0 <= v < cfg["vocab_size"] for v in raw):
            fail("prompt_ids は、文脈以内の 1 以上の語彙の ID の列にしてください")
        prompt_ids = torch.tensor(raw, dtype=torch.long)
    else:
        prompt_ids = encode_bpe(torch.tensor(list(prompt.encode("utf-8")), dtype=torch.long), merges, cfg.get("pre_tokenizer", "none"))
    ids, prompt_len = prompt_ids.tolist(), len(prompt_ids)
    precision = req.get("precision", "fp32")
    if precision not in ("fp32", "bf16"):
        fail("precision は fp32 か bf16 にしてください（推論の計算の精度）")
    for nxt in _sample_ids(model, ids, ctx, max_new, temperature, gen, device, bf16=precision == "bf16",
                           top_k=top_k, top_p=top_p, repetition_penalty=penalty):
        ids.append(nxt)
        if on_token is not None:
            on_token(ids, prompt_len, merges)
    return ids, merges, prompt_len, max_new


KV_DTYPES = ("int8",)  # KV キャッシュの量子化で選べる型（U531。None は従来の float のまま）


# {"責務":{"_kv_quant":"KV の一つの塊（B, 頭, T, 頭の次元）を、位置と頭ごとの最大値を尺度にした int8 に量子化する（U531）"},
#  "処理":["最後の次元の絶対値の最大を 127 で割って尺度にする（0 は 1 にする）","尺度で割って丸め、int8 にする"],
#  "引数":{"t":"float のテンソル"},"戻り値":{"packed":"(int8 の値, 尺度, 元の型)"},
#  "補足":["尺度は位置ごとなので、新しい位置を足しても過去の位置の量子化は変わらない"]}
def _kv_quant(t):
    scale = (t.detach().abs().amax(dim=-1, keepdim=True).float() / 127.0)
    scale = torch.where(scale == 0, torch.ones_like(scale), scale)
    return torch.clamp(torch.round(t.float() / scale), -127, 127).to(torch.int8), scale, t.dtype


# {"責務":{"_kv_dequant":"_kv_quant の結果を元の型の float に戻す（U531）"},
#  "引数":{"packed":"(int8 の値, 尺度, 元の型)"},"戻り値":{"t":"float のテンソル"}}
def _kv_dequant(packed):
    q, scale, dtype = packed
    return (q.float() * scale).to(dtype)


# {"責務":{"_kv_pack":"層ごとの KV（鍵, 値）を量子化して持つ。過去の分は量子化済みのまま残し、新しい位置（末尾）だけを量子化して足す（U531）"},
#  "処理":["KV が（鍵, 値）の組でなければ（線形状態など）そのまま返す","過去が無ければ全体を、あれば末尾 1 位置だけを量子化して連結する"],
#  "引数":{"old":"過去の量子化済みの組か None","kv":"今の step が返した完全な（鍵, 値）"},
#  "戻り値":{"packed":"量子化済みの（鍵, 値）の組。それぞれ (int8, 尺度, 型)"}}
def _kv_pack(old, kv):
    if not isinstance(kv, tuple):
        return kv
    parts = []
    for i, full in enumerate(kv):
        if old is None:
            parts.append(_kv_quant(full))
        else:
            q, scale, dtype = old[i]
            nq, nscale, _ = _kv_quant(full[:, :, -1:])
            parts.append((torch.cat([q, nq], dim=2), torch.cat([scale, nscale], dim=2), dtype))
    return tuple(parts)


# {"責務":{"_kv_unpack":"量子化済みの KV を、モデルの step に渡せる float の（鍵, 値）に戻す（U531）"},
#  "引数":{"packed":"_kv_pack の結果か None か線形状態"},"戻り値":{"kv":"float の（鍵, 値）か、そのままの値"}}
def _kv_unpack(packed):
    if isinstance(packed, tuple):
        return tuple(_kv_dequant(p) for p in packed)
    return packed


# {"責務":{"_step_cached":"キャッシュを使って一つ進める。kv_dtype が指定なら、キャッシュは量子化したまま持ち、step の間だけ float に戻す（U531）"},
#  "引数":{"model":"言語モデル","tok":"語彙の番号","pos":"位置","caches":"層ごとのキャッシュ","kv_dtype":"None か \"int8\"","device":"実行先"},
#  "戻り値":{"result":"(ロジット, 新しいキャッシュ)"},"補足":["kv_dtype が None なら従来と同じ呼び出しだけをする"]}
def _step_cached(model, tok, pos, caches, kv_dtype, device):
    x = torch.tensor([[tok]], dtype=torch.long, device=device)
    if kv_dtype is None:
        return model.step(x, pos, caches)
    logits, full = model.step(x, pos, [_kv_unpack(c) for c in caches])
    return logits, [_kv_pack(old, kv) for old, kv in zip(caches, full)]


# {"責務":{"_sample_ids":"履歴から次の値を一つずつ選ぶ。generate と stream で同じ規則を使うため、ここに一つだけ置く"},
#  "処理":["履歴の末尾 ctx 個を文脈にし、既定でなければ罰則・top_k・top_p で logits を絞り、temperature が 0 なら最大の値、それ以外は確率に比例して選ぶ","選んだ値を yield する（呼び出し側が履歴に足す）"],
#  "引数":{"model":"学習済みの言語モデル","ids":"現在の履歴（読むだけ）","ctx":"文脈の長さ","max_new":"選ぶ個数","temperature":"0 以上の温度","gen":"乱数の生成器","device":"実行先","top_k":"上位の個数（0 は使わない）","top_p":"累積確率の上限（1 は使わない）","repetition_penalty":"繰り返しの罰則（1 は使わない。U458）","kv_dtype":"KV キャッシュの型。None は従来の float、\"int8\" は量子化して持つ（U531）"},
#  "戻り値":"次の値（int）を max_new 回 yield する生成器",
#  "副作用":"乱数の生成器の状態を進める"}
def _sample_ids(model, ids, ctx, max_new, temperature, gen, device, bf16=False, top_k=0, top_p=1.0, repetition_penalty=1.0, kv_dtype=None):
    if kv_dtype is not None and kv_dtype not in KV_DTYPES:
        raise ValueError(f"kv_dtype は {KV_DTYPES} のどれかか None にしてください")
    local = list(ids)
    # 文脈に収まる間は KV キャッシュで一つずつ計算する（速い）。文脈を超えたら従来の再計算に切り替える
    use_cache = isinstance(model, (TransformerLM, LlamaLM, HybridLM))
    caches = None
    # bf16 の指定時は自動混合精度で計算する（値は fp32 に戻して選ぶ）
    with torch.no_grad(), torch.autocast(device_type=device.type, dtype=torch.bfloat16, enabled=bf16):
        for _ in range(max_new):
            if use_cache and len(local) <= ctx:
                if caches is None:
                    caches, logits = [None] * len(model.blocks), None
                    for pos, tok in enumerate(local):
                        logits, caches = _step_cached(model, tok, pos, caches, kv_dtype, device)
                else:
                    logits, caches = _step_cached(model, local[-1], len(local) - 1, caches, kv_dtype, device)
                logits = logits[0]
            else:
                use_cache, caches = False, None
                x = torch.tensor([local[-ctx:]], dtype=torch.long, device=device)
                logits = model(x)[0, -1]
            logits = logits.float()
            if top_k or top_p < 1.0 or repetition_penalty != 1.0:  # 既定は従来と同じ（何もしない）
                logits = _filter_logits(logits, local, top_k, top_p, repetition_penalty)
            if temperature == 0:
                nxt = int(torch.argmax(logits).item())
            else:
                probs = F.softmax(logits / temperature, dim=-1)
                nxt = int(torch.multinomial(probs.cpu(), 1, generator=gen).item())
            local.append(nxt)
            yield nxt


# {"責務":{"count_chars":"評価データの文字数（UTF-8 として数えた文字数）を返す。バイト数との違いを出すため"},
#  "処理":["ファイルを UTF-8 として読み、文字の数を数える"],
#  "引数":{"path":"データのパス"},"戻り値":{"chars":"文字数（int）"},
#  "エラー":"UTF-8 として読めなければ INVALID_INPUT にする"}
def count_chars(path):
    raw = read_dataset_bytes(path)
    try:
        return len(raw.decode("utf-8"))
    except UnicodeDecodeError:
        fail("データは UTF-8 で書いてください")


# {"責務":{"evaluate":"成果物の言語モデルを、与えたテキストで評価する（損失と複雑さ）"},
#  "引数":{"req":"入力（model_dir・dataset）"},"戻り値":{"result":"損失と複雑さ"}}
def evaluate(req):
    model_dir, dataset = need_str(req, "model_dir"), need_str(req, "dataset")
    device = pick_device(req.get("device", "auto"))
    model, cfg, merges = load_model(model_dir, device)
    raw = load_tokens(dataset, dataset_kinds(req))
    tokens = encode_bpe(raw, merges, cfg.get("pre_tokenizer", "none"))
    if len(tokens) <= cfg["context"] + 1:
        fail("評価データが短すぎます（context より長いデータにしてください）")
    loss, predicted = evaluate_loss_counted(model, tokens, cfg["context"], cfg["batch_size"], device)
    if not math.isfinite(loss):
        fail("評価の損失が有限になりません")
    return {"loss": loss, "perplexity": safe_exp(loss), "bytes": len(raw), "tokens": len(tokens),
            "chars": count_chars(dataset), "predicted_tokens": predicted, "device": str(device)}


# {"責務":{"write_safetensors":"重みを safetensors 形式（ヘッダーの長さ・JSON のヘッダー・float32 の生データ）で書く"},
#  "処理":["名前順に並べ、各テンソルの形と範囲をヘッダーに書く","ヘッダーは8バイト境界に空白で揃える","一時ファイルに書いてから置き換える"],
#  "引数":{"path":"書き出し先","state":"テンソルの辞書（float32 のみ）"},"戻り値":{"bytes":"書いた大きさ"}}
def write_safetensors(path, state):
    header, blobs, offset = {"__metadata__": {"format": "pt", "producer": "open-llm-learner"}}, [], 0
    for name in sorted(state):
        t = state[name].detach().to("cpu").contiguous()
        if t.dtype != torch.float32:
            fail(f"書き出せない型です（float32 のみ）: {name}")
        flat = t.reshape(-1).tolist()
        raw = array.array("f", flat)
        if sys.byteorder == "big":
            raw.byteswap()  # safetensors はリトルエンディアン
        data = raw.tobytes()
        header[name] = {"dtype": "F32", "shape": list(t.shape), "data_offsets": [offset, offset + len(data)]}
        blobs.append(data)
        offset += len(data)
    head = json.dumps(header, separators=(",", ":")).encode("utf-8")
    head += b" " * (-len(head) % 8)  # 8 バイト境界に揃える（仕様どおり空白で埋める）
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(len(head).to_bytes(8, "little"))
        f.write(head)
        for data in blobs:
            f.write(data)
    os.replace(tmp, path)
    return 8 + len(head) + offset


# {"責務":{"export":"成果物の重みを、他の実行環境で読める safetensors 形式で書き出す"},
#  "引数":{"req":"入力（model_dir・out_path）"},"戻り値":{"result":"書き出し先・テンソル数・パラメータ数・大きさ"}}
# {"責務":{"gguf_value":"GGUF の項目の値を、型の番号と中身のバイト列にする"},
#  "処理":["型の指定（(型名, 値) の組）があれば、その型で書く","無ければ値から型を決める（文字列・整数は u64・小数は f32・文字列の列・整数の列）"],
#  "引数":{"v":"値、または (型名, 値) の組"},"戻り値":{"raw":"型の番号（uint32）と中身のバイト列"},
#  "エラー":{"ValueError":"対応しない型のとき"}}
def gguf_value(v):
    if isinstance(v, tuple):
        kind, val = v
    elif isinstance(v, bool):
        raise ValueError("GGUF の項目に真偽は使えません")
    elif isinstance(v, str):
        kind, val = "str", v
    elif isinstance(v, int):
        kind, val = "u64", v
    elif isinstance(v, float):
        kind, val = "f32", v
    elif isinstance(v, list) and all(isinstance(x, str) for x in v):
        kind, val = "arr_str", v
    elif isinstance(v, list) and all(isinstance(x, int) for x in v):
        kind, val = "arr_i32", v
    else:
        raise ValueError("GGUF の項目の型に対応していません")
    def sval(x):
        raw = x.encode("utf-8")
        return struct.pack("<Q", len(raw)) + raw
    scalar = {"u32": (4, "<I"), "i32": (5, "<i"), "f32": (6, "<f"), "u64": (10, "<Q")}
    if kind == "str":
        return struct.pack("<I", 8) + sval(val)
    if kind in scalar:
        code, fmt = scalar[kind]
        return struct.pack("<I", code) + struct.pack(fmt, val)
    if kind == "arr_str":
        return struct.pack("<IIQ", 9, 8, len(val)) + b"".join(sval(x) for x in val)
    if kind == "arr_i32":
        return struct.pack("<IIQ", 9, 5, len(val)) + b"".join(struct.pack("<i", x) for x in val)
    raise ValueError("GGUF の項目の型に対応していません")


# GGUF に書ける重みの型名 → (ggml の型番号, torch の型)
# q4_0・q5_0・q4_1・q5_1 は quantize.GGUF_BLOCK_QUANTS が量子化の関数を持つブロック量子化の型（型番号は同じ。U585）
GGUF_DTYPES = {"f32": (0, torch.float32), "f16": (1, torch.float16), "q8_0": (8, torch.float32), "q4_0": (2, torch.float32),
               "q5_0": (6, torch.float32), "q4_1": (3, torch.float32), "q5_1": (7, torch.float32)}
BLOCK_QUANT_DTYPES = ("q4_0", "q5_0", "q4_1", "q5_1")  # quantize.GGUF_BLOCK_QUANTS を引いて書く型（1 次元は F32 のまま。U585）
# 量子化して書く型（q8_0 と、ブロック量子化の型）。1 次元のテンソルは、どの型でも F32 のまま書く（U622）
QUANT_DTYPES = ("q8_0",) + BLOCK_QUANT_DTYPES


# {"責務":{"quantize_q8_0":"テンソルを ggml の Q8_0 のバイト列にする（32 要素ごとに f16 の scale 1 つ + int8 を 32 個、1 ブロック 34 バイト）"},
#  "処理":["要素数が 32 の倍数か確かめる","32 要素ごとに scale = max(|x|)/127 を求める（最大が 0 なら scale も量子化値も 0）","q = round(x/scale) を -127〜127 に収める","scale を f16 にして int8 の並びと連結する"],
#  "引数":{"tensor":"量子化するテンソル（形は問わない。平坦化して使う）","name":"エラー表示用のテンソル名"},
#  "戻り値":{"raw":"ブロックの並び（バイト列。長さ = 要素数/32 × 34）"},
#  "エラー":{"InputError":"要素数が 32 の倍数でない時"},
#  "補足":["scale はファイルに書く f16 に丸めてから割る（読み戻した値との誤差を scale の半分以内にするため）"]}
def quantize_q8_0(tensor, name="tensor"):
    flat = tensor.detach().to(torch.float32).contiguous().reshape(-1)
    if flat.numel() % 32 != 0:
        fail(f"q8_0 は要素数が 32 の倍数のテンソルだけ書けます（{name}: {flat.numel()} 要素）")
    blocks = flat.reshape(-1, 32)
    # ブロックごとの scale（f16 に丸めた値）
    scale = (blocks.abs().amax(dim=1) / 127.0).to(torch.float16)
    sf = scale.to(torch.float32).unsqueeze(1)
    safe = torch.where(sf == 0, torch.ones_like(sf), sf)
    q = torch.where(sf == 0, torch.zeros_like(blocks), torch.round(blocks / safe)).clamp(-127, 127).to(torch.int8)
    out = bytearray()
    sb, qb = scale.numpy().tobytes(), q.numpy().tobytes()
    for i in range(blocks.shape[0]):
        out += sb[2 * i:2 * i + 2] + qb[32 * i:32 * i + 32]
    return bytes(out)


# {"責務":{"dequantize_q8_0":"quantize_q8_0 のバイト列を f32 のテンソルに戻す（書いた重みと同じ値を、比較の基準として作るため）"},
#  "処理":["34 バイトずつ区切り、先頭 2 バイトの f16 の scale を読む","残りの 32 バイトの int8 に scale を掛ける","形に並べ直す"],
#  "引数":{"raw":"quantize_q8_0 のバイト列","shape":"戻す形（要素数の積がブロックの要素数と合うこと）"},
#  "戻り値":{"tensor":"f32 のテンソル"},
#  "補足":["quantize_q8_0 の逆（読み戻しの誤差を確かめるため）"]}
def dequantize_q8_0(raw, shape):
    arr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 34)
    scale = arr[:, :2].copy().view(np.float16).astype(np.float32)  # ブロックごとの scale（f16）
    q = arr[:, 2:].copy().view(np.int8).astype(np.float32)
    return torch.from_numpy((q * scale).reshape(tuple(shape)).copy())


# {"責務":{"write_gguf":"重みを GGUF（版 3）の形で一つのファイルに書く。浮動小数（F32）の重みと、項目（メタデータ）を入れる"},
#  "処理":["ヘッダ（マジック・版・テンソルの数・項目の数）を書く","項目（キーと型と値）を書く","テンソルの名前・次元（ggml の順）・型・位置を書く","データを 32 バイトの境界に合わせて並べる"],
#  "引数":{"out_path":"書き出すファイル","state":"重みの辞書（名前→テンソル）","meta":"項目の辞書（値は gguf_value の型に従う）","dtype":"重みの型。\"f32\"（既定）・\"f16\"・\"q8_0\"・\"q4_0\"・\"q5_0\"・\"q4_1\"・\"q5_1\" だけ"},
#  "戻り値":{"size":"書いたバイト数"},
#  "エラー":{"InputError":"dtype が GGUF_DTYPES に無い時、または q8_0 とブロック量子化の型（q4_0・q5_0・q4_1・q5_1）でテンソルの要素数が 32 の倍数でない時"},
#  "補足":["ggml の次元は torch の形を逆にして書く","整列は 32 バイト（GGUF の既定の alignment）","型番号は ggml の F32=0・F16=1。F16 は半精度のバイト列で書く","Q8_0 は型番号 8（quantize_q8_0 のブロック形式）","Q4_0 は型番号 2（quantize.quantize_q4_0 のブロック形式。U471）","Q4_0 でも 1 次元のテンソル（正規化の重み）は F32 のまま書く（llama.cpp が F32 を要求するため）","q8_0 も同じ規則で、1 次元は F32 のまま書く（U622。q8_0 で 1 次元を Q8_0 にすると llama.cpp が binary_op: unsupported types f32,q8_0 で止まる）","Q5_0（6）・Q4_1（3）・Q5_1（7）は quantize.GGUF_BLOCK_QUANTS から（型番号, 量子化関数）を引いて書く。1 次元は同じく F32（U585）"]}
def write_gguf(out_path, state, meta, dtype="f32"):
    if dtype not in GGUF_DTYPES:
        fail(f"GGUF の重みの型は {'・'.join(GGUF_DTYPES)} のどれかです（指定: {dtype!r}）")
    ggml_type, torch_dtype = GGUF_DTYPES[dtype]
    GGUF_ALIGN = 32
    def s_(text):
        # 文字列は長さ（uint64）と UTF-8 のバイト列で書く
        raw = text.encode("utf-8")
        return struct.pack("<Q", len(raw)) + raw
    header = b"GGUF" + struct.pack("<IQQ", 3, len(state), len(meta))
    kvs = b"".join(s_(k) + gguf_value(v) for k, v in meta.items())
    names = list(state.keys())
    offsets, data_parts, pos = {}, [], 0
    for name in names:
        if dtype == "q8_0" and state[name].ndim >= 2:  # 1 次元（正規化の重み）は llama.cpp が F32 を要求するため量子化しない（U622）
            raw = quantize_q8_0(state[name], name)
        elif dtype in BLOCK_QUANT_DTYPES and state[name].ndim >= 2:  # 1 次元（正規化の重み）は llama.cpp が F32 を要求するため量子化しない
            import quantize
            try:
                raw = quantize.GGUF_BLOCK_QUANTS[dtype][1](state[name], name)
            except ValueError as e:  # quantize.py は ValueError を投げるため、入力の誤りに直す
                fail(str(e))
        else:
            raw = state[name].detach().to(torch.float32 if dtype in BLOCK_QUANT_DTYPES else torch_dtype).contiguous().numpy().tobytes()
        pad = (-pos) % GGUF_ALIGN
        data_parts.append(b"\x00" * pad)
        pos += pad
        offsets[name] = pos
        data_parts.append(raw)
        pos += len(raw)
    infos = b""
    for name in names:
        dims = list(reversed(state[name].shape))
        infos += s_(name) + struct.pack("<I", len(dims)) + b"".join(struct.pack("<Q", d) for d in dims)
        tensor_type = 0 if dtype in QUANT_DTYPES and state[name].ndim < 2 else ggml_type  # 量子化型の 1 次元は F32（U622）
        infos += struct.pack("<IQ", tensor_type, offsets[name])  # 0 は F32・1 は F16・2 は Q4_0・8 は Q8_0
    body = header + kvs + infos
    body += b"\x00" * ((-len(body)) % GGUF_ALIGN)
    with open(out_path, "wb") as f:
        f.write(body)
        for part in data_parts:
            f.write(part)
    return len(body) + pos


# {"責務":{"gpt2_byte_chars":"バイト（0〜255）を、GPT-2 の BPE が使う表示用の一文字にする対応表を作る"},
#  "戻り値":{"table":"バイト→文字の辞書"},"補足":["llama.cpp の BPE（gpt2）の規則と同じ対応"]}
def gpt2_byte_chars():
    keep = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    codes = list(keep)
    extra = 0
    for b in range(256):
        if b not in keep:
            keep.append(b)
            codes.append(256 + extra)
            extra += 1
    return {b: chr(c) for b, c in zip(keep, codes)}


# {"責務":{"export":"成果物の重みを、他の実行環境で読める safetensors 形式で書き出す"},
#  "引数":{"req":"入力（model_dir・out_path）"},"戻り値":{"result":"書き出し先・テンソル数・パラメータ数・大きさ"}}
def export(req):
    model_dir, out_path = need_str(req, "model_dir"), need_str(req, "out_path")
    # 成果物が無いのは利用者が直せる入力の誤りなので、読込みの前に確かめて INVALID_INPUT を返す（load_model と同じ案内）
    if not (os.path.isfile(os.path.join(model_dir, "config.json")) and os.path.isfile(os.path.join(model_dir, "model.pt"))):
        fail("成果物のフォルダに config.json と model.pt がありません（train で作った out_dir を指定してください）")
    state = torch.load(os.path.join(model_dir, "model.pt"), map_location="cpu", weights_only=True)
    parent = os.path.dirname(os.path.abspath(out_path))
    if not os.path.isdir(parent):
        fail("書き出し先のフォルダがありません")
    size = write_safetensors(out_path, state)
    return {"out_path": out_path, "tensors": len(state),
            "parameters": sum(t.numel() for t in state.values()), "bytes": size}



# {"責務":{"_artifact_format":"config.json が無い成果物（n-gram・SSM など）の形式名を、成果物の JSON の format から読む"},
#  "処理":["フォルダの直下の JSON ファイルを名前順に見る","format を持つ最初のファイルの値を返す"],
#  "引数":{"model_dir":"成果物のフォルダ"},
#  "戻り値":"形式名（str）。無ければ None",
#  "副作用":{"ファイル":"JSON を読む（書かない）"}}
def _artifact_format(model_dir):
    for name in sorted(os.listdir(model_dir)):
        if not name.endswith(".json") or name == "manifest.json":
            continue
        try:
            with open(os.path.join(model_dir, name), encoding="utf-8") as f:
                doc = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(doc, dict) and isinstance(doc.get("format"), str):
            return doc["format"]
    return None

# {"責務":{"export_manifest":"成果物の一覧（形式名・版・構造・各ファイルの sha256・テンソルの名前と形）を manifest.json として書く。純正 Runtime が読み込み前に整合を確かめるための形式"},
#  "引数":{"req":"model_dir（成果物のフォルダ）と out_path（書き出す manifest.json のパス）を持つ入力"},
#  "戻り値":{"result":"out_path・files（記録したファイル数）・tensors（テンソル数）"},
#  "副作用":"out_path に manifest.json を書く",
#  "エラー":"成果物が無い・書き出し先が無い時は INVALID_INPUT"}
# 補足: 形式名 open-llm-learner.manifest、版 1。ファイルの sha256 は読込み時の改ざん・破損の検出に使う。
def export_manifest(req):
    import hashlib
    model_dir, out_path = need_str(req, "model_dir"), need_str(req, "out_path")
    if not os.path.isdir(model_dir) or not os.listdir(model_dir):
        fail("成果物のフォルダがありません（学習で作った out_dir を指定してください）")
    parent = os.path.dirname(os.path.abspath(out_path))
    if not os.path.isdir(parent):
        fail("書き出し先のフォルダがありません")
    cfg = {}
    if os.path.isfile(os.path.join(model_dir, "config.json")):
        with open(os.path.join(model_dir, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
    files = {}
    for name in sorted(os.listdir(model_dir)):
        full = os.path.join(model_dir, name)
        if not os.path.isfile(full) or name == "manifest.json":
            continue
        h = hashlib.sha256()
        with open(full, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        files[name] = {"sha256": h.hexdigest(), "bytes": os.path.getsize(full)}
    # 重み（model.pt）がある成果物だけテンソルの一覧を書く。線形分類など他の形式は、ファイルの照合だけにする
    tensors = {}
    if os.path.isfile(os.path.join(model_dir, "model.pt")):
        state = torch.load(os.path.join(model_dir, "model.pt"), map_location="cpu", weights_only=True)
        tensors = {k: {"shape": list(t.shape), "dtype": str(t.dtype).replace("torch.", "")} for k, t in state.items()}
    arch = cfg.get("arch") or cfg.get("format") or _artifact_format(model_dir)
    doc = {"format": "open-llm-learner.manifest", "format_version": "1", "arch": arch,
           "config": cfg, "files": files, "tensors": tensors}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2, sort_keys=True)
    return {"out_path": out_path, "files": len(files), "tensors": len(tensors)}


# {"責務":{"verify_manifest":"成果物の manifest.json があれば、形式・版と各ファイルの sha256 を確かめる（純正 Runtime の読込み前の確認）"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{"checked":"照合したファイル数（manifest が無ければ 0）"},
#  "エラー":"manifest の形式・版の違い、ファイルの欠け、sha256 の不一致は INVALID_INPUT"}
# 補足: manifest が無い成果物（export_manifest より前に作ったもの）は、照合せずに読める。
def verify_manifest(model_dir):
    import hashlib
    path = os.path.join(model_dir, "manifest.json")
    if not os.path.isfile(path):
        return 0
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError):
        fail("manifest.json を読めません（破損している可能性があります）")
    if doc.get("format") != "open-llm-learner.manifest" or doc.get("format_version") != "1":
        fail("manifest.json の形式または版が対応していません")
    files = doc.get("files")
    if not isinstance(files, dict) or not files:
        fail("manifest.json に照合するファイルの記録がありません")
    for name, rec in files.items():
        full = os.path.join(model_dir, name)
        if not os.path.isfile(full):
            fail(f"manifest に記録されたファイル {name} がありません")
        h = hashlib.sha256()
        with open(full, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        if not isinstance(rec, dict) or h.hexdigest() != rec.get("sha256"):
            fail(f"ファイル {name} の sha256 が manifest と一致しません（差し替えまたは破損の可能性）")
    return len(files)


# {"責務":{"runtime_generate":"純正 Runtime の生成: 読込み前に成果物を照合してから generate と同じ規則で生成する"},
#  "引数":{"req":"generate と同じ入力（model_dir・prompt・max_new_tokens・temperature・seed）"},
#  "戻り値":{"result":"generate の結果"},"エラー":"照合の失敗・generate の誤りは INVALID_INPUT"}
def runtime_generate(req):
    verify_manifest(need_str(req, "model_dir"))
    return generate(req)


# {"責務":{"runtime_generate_stream":"純正 Runtime の逐次生成: 生成と同じ規則で続きを作り、トークンごとの差分（text）を chunks の配列で返す"},
#  "処理":["成果物を照合してから _generate_core で生成する","生成したトークンごとに、そこまでの続きのバイト列を増分の UTF-8 復号器で文字列にし、増えた分を chunk にする"],
#  "引数":{"req":"generate と同じ入力（model_dir・prompt・max_new_tokens・temperature・seed・device）"},
#  "戻り値":{"chunks":"{index（1 始まりのトークン番号）, text（増えた文字列。空の差分は含めない）} の配列","text":"連結した続きの文字列（generate の continuation と同じ）","new_tokens":"生成したトークン数"},
#  "副作用":{"ファイル":"成果物を読む"},
#  "エラー":"照合の失敗・入力の誤りは INVALID_INPUT。計算量は生成したトークン数の二乗に比例する（トークンごとに続き全体を復号するため）"}
# {"責務":{"generate_text_iter":"生成の文字列の増分を一つずつ返す生成器（パッケージの段階応答に使う）"},
#  "処理":["要求を generate と同じ規則で検査し、モデルを読む","選んだ値ごとに増えた文字を、UTF-8 の途中を崩さずに返す","停止の文字列が出たら止める"],
#  "引数":{"req":"model_dir・prompt・max_new_tokens・temperature・seed・stop（任意）"},
#  "戻り値":"増えた文字列（str）を順に yield する生成器","エラー":"誤りは ValueError（fail と同じ規則）",
#  "副作用":{"ファイル":"なし"}}
def generate_text_iter(req):
    device = pick_device(req.get("device", "auto"))
    model_dir, prompt = need_str(req, "model_dir"), need_str(req, "prompt")
    max_new = req.get("max_new_tokens", 100)
    if not is_int(max_new) or not (1 <= max_new <= 4096):
        fail("max_new_tokens は 1 から 4096 の整数にしてください")
    temperature = req.get("temperature", 0.8)
    if not is_number(temperature) or not math.isfinite(float(temperature)) or float(temperature) < 0:
        fail("temperature は 0 以上の有限な数にしてください")
    seed = req.get("seed", 0)
    if not is_int(seed) or not (0 <= seed <= MAX_SEED):
        fail(f"seed は 0 から {MAX_SEED} までの整数にしてください")
    top_k, top_p, penalty = sampling_options(req)
    model, cfg, merges = load_model(model_dir, device)
    gen = torch.Generator().manual_seed(seed)
    ids = encode_bpe(torch.tensor(list(prompt.encode("utf-8")), dtype=torch.long), merges, cfg.get("pre_tokenizer", "none")).tolist()
    prompt_len = len(ids)
    dec = codecs.getincrementaldecoder("utf-8")(errors="replace")
    prev = b""
    stopper = stopping.StreamStopper(stopping.check_stops(req.get("stop")))
    for nxt in _sample_ids(model, ids, cfg["context"], max_new, float(temperature), gen, device,
                           top_k=top_k, top_p=top_p, repetition_penalty=penalty):
        ids.append(nxt)
        cur = decode_bpe(ids[prompt_len:], merges)
        piece = stopper.feed(dec.decode(cur[len(prev):]))
        prev = cur
        if piece:
            yield piece
        if stopper.done:
            return
    tail = stopper.finish() + dec.decode(b"", final=True)
    if tail:
        yield tail


def runtime_generate_stream(req):
    verify_manifest(need_str(req, "model_dir"))
    dec = codecs.getincrementaldecoder("utf-8")(errors="replace")
    chunks = []
    stopper = stopping.StreamStopper(stopping.check_stops(req.get("stop")))
    count = [0]

    hf = _hf_tokenizer_for_prompt(req)  # HF 語彙の成果物への文字列の prompt（U313）
    prev = [b"" if hf is None else ""]

    def on_token(ids, prompt_len, merges):
        # 選んだ一つごとに、増えた文字列を EVENT として送る（Core へ逐次届く）。停止の文字列が出たら生成を止める
        cont = ids[prompt_len:]
        count[0] = len(cont)
        if hf is not None:
            # HF の語彙は、decode の結果が前回の結果の続きになった時だけ増えた分を送る（途中の不完全な文字は次に送る）
            cur = hf.decode(cont)
            if not cur.startswith(prev[0]):
                return
            text = stopper.feed(cur[len(prev[0]):])
            prev[0] = cur
        else:
            cur = decode_bpe(cont, merges)
            text = stopper.feed(dec.decode(cur[len(prev[0]):]))
            prev[0] = cur
        if text:
            chunk = {"index": len(cont), "text": text}
            chunks.append(chunk)
            emit("token", chunk)
        if stopper.done:
            raise stopping.StopGeneration()

    try:
        ids, merges, prompt_len, max_new = _generate_core(req, on_token=on_token, hf=hf)
        tail = stopper.finish() + ("" if hf is not None else dec.decode(b"", final=True))
    except stopping.StopGeneration:
        tail = ""
        max_new = count[0]
    if tail:
        chunk = {"index": count[0], "text": tail}
        chunks.append(chunk)
        emit("token", chunk)
    return {"chunks": chunks, "text": "".join(c["text"] for c in chunks), "new_tokens": max_new,
            "stopped": stopper.done}


# {"責務":{"runtime_evaluate":"純正 Runtime の評価: 読込み前に成果物を照合してから evaluate と同じ規則で評価する"},
#  "引数":{"req":"evaluate と同じ入力（model_dir・dataset）"},"戻り値":{"result":"evaluate の結果"},
#  "エラー":"照合の失敗・evaluate の誤りは INVALID_INPUT"}
def runtime_evaluate(req):
    verify_manifest(need_str(req, "model_dir"))
    return evaluate(req)


# {"責務":{"runtime_generate_batch":"純正 Runtime のバッチ生成: 一つの成果物の照合を一度だけ行い、prompts を順に生成する"},
#  "処理":["成果物を一度だけ照合する","prompts の各々を generate と同じ規則で生成する（同じ seed で、順に処理する）"],
#  "引数":{"req":"model_dir・prompts（1〜16 件の文字列の配列）・max_new_tokens・temperature・seed・device"},
#  "戻り値":{"results":"prompts と同じ順の生成結果の配列（各 text）"},
#  "副作用":{"ファイル":"成果物を読む"},"エラー":"照合の失敗・件数や値の誤りは INVALID_INPUT。同時処理（並列）は行わない"}
def runtime_generate_batch(req):
    model_dir = need_str(req, "model_dir")
    prompts = req.get("prompts")
    if not isinstance(prompts, list) or not (1 <= len(prompts) <= 16) or not all(isinstance(p, str) and p for p in prompts):
        fail("prompts は 1〜16 件の空でない文字列の配列にしてください")
    verify_manifest(model_dir)
    results = []
    for prompt in prompts:
        one = dict(req, prompt=prompt)
        results.append({"text": generate(one)["text"]})
    return {"results": results}


# {"責務":{"runtime_determinism":"同じ入力で生成を二度行い、結果が一致するかを返す（決定性の検証。op: runtime_determinism）"},
#  "処理":["成果物を照合する","generate を同じ入力で二度呼ぶ","二つの text が同じかを返す"],
#  "引数":{"req":"generate と同じ入力（model_dir・prompt・max_new_tokens・temperature・seed）"},
#  "戻り値":{"same":"二つの結果が同じなら真","text":"一度目の生成結果"},"副作用":{"ファイル":"成果物を読む"},
#  "エラー":"照合・入力の誤りは INVALID_INPUT"}
def runtime_determinism(req):
    verify_manifest(need_str(req, "model_dir"))
    first = generate(req)["text"]
    second = generate(req)["text"]
    return {"same": first == second, "text": first}


# {"責務":{"task_check":"Task の入出力種別と Runtime の Capability の矛盾を拒否する（op: task_check）"},
#  "引数":{"req":"task（{input, output}）と runtime（Runtime 名）"},"戻り値":{"ok":"矛盾が無ければ真"},
#  "エラー":"矛盾・未知の種別・未知の Runtime は INVALID_INPUT"}
def task_check(req):
    try:
        ok = judgment.check_task(req.get("task"), req.get("runtime"))
    except ValueError as e:
        fail(str(e))
    return {"ok": ok}


# {"責務":{"judgment_op":"判断ラベルを予測する（op: judgment_predict）。ValueError を INVALID_INPUT にする"},
#  "引数":{"req":"model_dir と text"},"戻り値":{"label":"予測したラベル","probability":"確率"},
#  "エラー":"Task の矛盾・成果物の誤り・集合に無いラベルは INVALID_INPUT"}
# {"責務":{"runtime_judgment_predict":"判断ラベルの予測を、読込み前の照合（manifest.json）を通してから行う（op: runtime_judgment_predict）"},
#  "処理":["manifest.json があれば照合する（改ざん・形式違いは拒否）","judgment_predict と同じ規則で予測する"],
#  "引数":{"req":"judgment_predict と同じ入力（model_dir・text）"},"戻り値":{"label":"予測したラベル","probability":"確率"},
#  "エラー":"照合の失敗・入力の誤りは INVALID_INPUT"}
def runtime_judgment_predict(req):
    try:
        verify_manifest(need_str(req, "model_dir"))
    except (ValueError, OSError) as e:
        fail(str(e))
    return judgment_op(req)


# {"責務":{"runtime_caption":"画像から説明文を生成する前に、成果物の照合（manifest.json）を通す（op: runtime_caption）"},
#  "処理":["manifest.json があれば照合する（改ざん・形式違いは拒否）","img2txt_generate と同じ規則で生成する"],
#  "引数":{"req":"img2txt_generate と同じ入力（model_dir・pixels・max_new_tokens）"},"戻り値":{"text":"生成した説明文"},
#  "エラー":"照合の失敗・入力の誤りは INVALID_INPUT"}
def runtime_caption(req):
    try:
        verify_manifest(need_str(req, "model_dir"))
    except (ValueError, OSError) as e:
        fail(str(e))
    return img2txt_generate_op(req)


def image_label_op(fn):
    # image_label の関数を、ValueError と OSError を INVALID_INPUT にする形で包む
    def run(req):
        try:
            return fn(req)
        except (ValueError, OSError) as e:
            fail(str(e))
    return run


def runtime_image_label_predict(req):
    # 読込み前に manifest.json を照合してから、画像の判断を行う
    try:
        verify_manifest(need_str(req, "model_dir"))
    except (ValueError, OSError) as e:
        fail(str(e))
    return image_label_op(image_label.image_label_predict)(req)


# {"責務":{"pipeline_run":"op の手順（spec.steps）を順に実行し、各結果と失敗の場所を返す（op: pipeline_run）"},
#  "処理":["許された op（この表の名前）だけを呼ぶ","各手順の結果を save_as で保存し、後の引数に ${名前.キー} で渡す"],
#  "引数":{"req":"spec（{steps: [{op, args, save_as}]}）"},"戻り値":{"ok":"全部成功なら真","steps":"手順ごとの報告"},
#  "エラー":"手順の形の誤りは INVALID_INPUT。手順の中の失敗は報告に入れて返す"}
def pipeline_run_op(req):
    def call(op, args):
        return OPS[op](args)
    try:
        return pipeline.run(req.get("spec"), set(OPS), call)
    except ValueError as e:
        fail(str(e))


def strata_judge_op(req):
    try:
        return strata_judge.strata_judge(req)
    except (ValueError, OSError) as e:
        fail(str(e))


def dataset_check_op(req):
    try:
        return datacheck.dataset_check(req)
    except (ValueError, OSError) as e:
        fail(str(e))


def eval_table_op(req):
    # evaltable の評価に、n-gram と神経の評価を渡す（循環 import を避けるため引数で渡す）
    try:
        return evaltable.evaluate_all(req, ngram.ngram_evaluate, evaluate, ssm.ssm_evaluate, img2txt.img2txt_evaluate)
    except (ValueError, OSError) as e:  # InputError も ValueError の子なのでここで拾う
        fail(str(e))


def judgment_train_op(req):
    try:
        return judgment.judgment_train(req)
    except (ValueError, OSError) as e:
        fail(str(e))


def judgment_report_op(req):
    try:
        return judgment.judgment_report(req)
    except (ValueError, OSError) as e:
        fail(str(e))


def judgment_op(req):
    try:
        return judgment.judgment_predict(req)
    except ValueError as e:
        fail(str(e))


# {"責務":{"img2txt_train_op":"画像と説明文の学習（op: img2txt_train）。ValueError を INVALID_INPUT にする"},
#  "引数":{"req":"img2txt.img2txt_train の入力"},"戻り値":{"result":"学習の結果"},"エラー":"不正な入力は INVALID_INPUT"}
def vit_features_op(req):
    try:
        return vit_encoder.vit_features(req)
    except (ValueError, OSError) as e:
        fail(str(e))


def img2txt_evaluate_op(req):
    try:
        return img2txt.img2txt_evaluate(req)
    except (ValueError, OSError) as e:
        fail(str(e))


def img2txt_train_op(req):
    try:
        return img2txt.img2txt_train(req)
    except (ValueError, OSError) as e:
        fail(str(e))


# {"責務":{"img2txt_generate_op":"画像から説明文を生成する（op: img2txt_generate）。ValueError を INVALID_INPUT にする"},
#  "引数":{"req":"img2txt.img2txt_generate の入力"},"戻り値":{"result":"生成された説明文"},"エラー":"不正な入力は INVALID_INPUT"}
def img2txt_generate_op(req):
    try:
        return img2txt.img2txt_generate(req)
    except (ValueError, OSError) as e:
        fail(str(e))


# {"責務":{"txt2img_request":"LLM の指示を画像生成 Runtime への要求にする（op: txt2img_request）。ValueError を INVALID_INPUT にする"},
#  "引数":{"req":"txt2img.build_request の入力"},"戻り値":{"result":"要求の辞書"},"エラー":"不正な入力は INVALID_INPUT"}
def txt2img_request(req):
    try:
        return txt2img.build_request(req)
    except ValueError as e:
        fail(str(e))


# {"責務":{"preflight_op":"BPE の成果物（tokenizer_dir）の統合の規則で token 数を数え、Dataset の事前検査（preflight）を行う（op: preflight）"},
#  "処理":["tokenizer_dir が有れば統合の規則と設定を読む","文の token 数を数える関数を作る","preflight.preflight に渡して報告を返す"],
#  "引数":{"req":"preflight と同じ引数（tokenizer_dir・max_tokens を追加できる）"},"戻り値":{"result":"preflight の報告"},"エラー":"不正な入力は INVALID_INPUT"}
def preflight_op(req):
    tdir = req.get("tokenizer_dir")
    if tdir is None:
        return preflight.preflight(req)
    if not isinstance(tdir, str) or not tdir:
        fail("tokenizer_dir は空でない文字列にしてください")
    cfg_path = os.path.join(tdir, "config.json")
    if not os.path.isfile(cfg_path):
        fail("tokenizer_dir に config.json がありません")
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)
    merges = load_merges(tdir, cfg)
    pre = cfg.get("pre", "none")

    def count_tokens(text):
        raw = torch.tensor(list(text.encode("utf-8")), dtype=torch.long)
        return int(encode_bpe(raw, merges, pre).numel())

    try:
        return preflight.preflight(req, count_tokens=count_tokens)
    except ValueError as e:
        fail(str(e))


# {"責務":{"runtime_contract_op":"全 Runtime の Capability 宣言を返す（op: runtime_contract）。ValueError を INVALID_INPUT にする"},
#  "引数":{"req":"（未使用）"},"戻り値":{"result":"Runtime 名から宣言への辞書"},"エラー":"宣言の検査に失敗すると INVALID_INPUT"}
def runtime_contract_op(req):
    try:
        return contract.contract_op(req)
    except ValueError as e:
        fail(str(e))


# {"責務":{"judgment_evaluate_op":"判断の正解率を返す（op: judgment_evaluate）。ValueError を INVALID_INPUT にする"},
#  "引数":{"req":"judgment.judgment_evaluate の入力"},"戻り値":{"result":"正解率と行数"},"エラー":"不正な入力は INVALID_INPUT"}
# {"責務":{"judgment_image_op":"画像の判断ラベルを予測する（op: judgment_image_predict）。ValueError を INVALID_INPUT にする"},
#  "引数":{"req":"judgment.judgment_image_predict の入力"},"戻り値":{"label":"予測したラベル","probability":"その確率"},"エラー":"不正な入力は INVALID_INPUT"}
def judgment_image_predict_op(req):
    try:
        return judgment.judgment_image_predict(req)
    except ValueError as e:
        fail(str(e))


# {"責務":{"judgment_image_train_op":"画像の判断 Task を学習する（op: judgment_image_train）。ValueError・OSError を INVALID_INPUT にする"},
#  "引数":{"req":"judgment.judgment_image_train の入力"},"戻り値":{"result":"image_label_train の結果（task を含む）"},"エラー":"不正な入力は INVALID_INPUT"}
def judgment_image_train_op(req):
    try:
        return judgment.judgment_image_train(req)
    except (ValueError, OSError) as e:
        fail(str(e))


# {"責務":{"judgment_image_evaluate_op":"画像の判断の正解率を返す（op: judgment_image_evaluate）。ValueError・OSError を INVALID_INPUT にする"},
#  "引数":{"req":"judgment.judgment_image_evaluate の入力"},"戻り値":{"result":"正解率と行数"},"エラー":"不正な入力は INVALID_INPUT"}
def judgment_image_evaluate_op(req):
    try:
        return judgment.judgment_image_evaluate(req)
    except (ValueError, OSError) as e:
        fail(str(e))


# {"責務":{"judgment_image_report_op":"画像の判断の評価表を返す（op: judgment_image_report）。ValueError・OSError を INVALID_INPUT にする"},
#  "引数":{"req":"judgment.judgment_image_report の入力"},"戻り値":{"result":"評価の表"},"エラー":"不正な入力は INVALID_INPUT"}
def judgment_image_report_op(req):
    try:
        return judgment.judgment_image_report(req)
    except (ValueError, OSError) as e:
        fail(str(e))


# {"責務":{"quantize_op":"配布用の量子化版を作る（op: quantize）。ValueError・OSError を INVALID_INPUT にする"},
#  "引数":{"req":"quantize.quantize の入力"},"戻り値":{"result":"水準・サイズ・損失"},"エラー":"不正な入力は INVALID_INPUT"}
def quantize_op(req):
    import quantize
    try:
        return quantize.quantize(req)
    except (ValueError, OSError) as e:
        fail(str(e))


def judgment_evaluate_op(req):
    try:
        return judgment.judgment_evaluate(req)
    except (ValueError, OSError) as e:
        fail(str(e))


# {"責務":{"llama_tensor_names":"Llama の構造の重みの名前（この MOD の名前→GGUF の名前）を作る"},
#  "引数":{"layers":"層の数"},"戻り値":{"names":"（この MOD の名前, GGUF の名前）の列"}}
def llama_tensor_names(layers):
    names = [("tok.weight", "token_embd.weight"), ("norm.weight", "output_norm.weight"), ("head.weight", "output.weight")]
    per_block = [("attn_norm.weight", "attn_norm.weight"), ("q.weight", "attn_q.weight"), ("k.weight", "attn_k.weight"),
                 ("v.weight", "attn_v.weight"), ("o.weight", "attn_output.weight"), ("ffn_norm.weight", "ffn_norm.weight"),
                 ("gate.weight", "ffn_gate.weight"), ("up.weight", "ffn_up.weight"), ("down.weight", "ffn_down.weight")]
    for i in range(layers):
        names += [(f"blocks.{i}.{mine}", f"blk.{i}.{theirs}") for mine, theirs in per_block]
    return names


# GGUF に書けない構造と、その理由（U721。黙って誤った GGUF を書かないため、理由付きで拒否する）
GGUF_UNSUPPORTED_ARCH = {k: v["reason"] for k, v in gguf_support_table.SUPPORTED.items() if not v["writable"]}  # 理由は対応表が正本（V4105）


# {"責務":{"_load_sparse_dense":"疎な保存（sparse.pt）を読み、密な重みの辞書に戻す（U925）"},
#  "処理":["sparse_store.load で読み戻す（load_model と同じ読込みの経路）","読めない・形式が違う時は理由付きの InputError にする"],
#  "引数":{"path":"sparse.pt のパス"},"戻り値":{"state":"名前からテンソルへの辞書（fp32 の密な重み）"},
#  "エラー":{"InputError":"ファイルが壊れている・形式が違う時"},
#  "補足":["展開の結果を保存する疎な形は作らない（展開して量子化するだけ）"]}
def _load_sparse_dense(path):
    # 疎な保存を密な重みに戻す。壊れた入力は、例外の種類によらず入力の誤りとして返す
    import sparse_store
    try:
        return sparse_store.load(path)
    except Exception as e:  # torch.load の失敗や形式違いを、入力の誤り（INVALID_INPUT）に直すため広く受ける
        fail(f"疎な保存（sparse.pt）を読めません: {e}")


# {"責務":{"export_gguf":"llama の成果物を、llama.cpp が読める GGUF（版 3・llama の構造・GPT-2 形式の BPE の語彙）へ書く"},
#  "処理":["成果物の config.json・model.pt（無ければ疎な保存の sparse.pt を展開）・tokenizer.json を読む","構造の項目（文脈・次元・層・頭・RoPE・正規化）と語彙（トークン・統合の規則）を入れる","重みを llama の名前で書く（疎な保存も密な重みに戻してから、dtype の量子化へ渡す）"],
#  "引数":{"req":"model_dir と out_path を持つ辞書。dtype（\"f32\" 既定・\"f16\"・\"q8_0\"・\"q4_0\"・\"q5_0\"・\"q4_1\"・\"q5_1\"）を任意で足せる"},"戻り値":{"result":"書いた先・テンソルの数・パラメータ数・バイト数"},
#  "エラー":{"InputError":"成果物が無い時・書き出し先が無い時・構造が llama でない時（理由つき。U721）・dtype が GGUF_DTYPES に無い時・sparse.pt が壊れている時（U925）"}}
def export_gguf(req):
    dtype = req.get("dtype", "f32")
    if dtype not in GGUF_DTYPES:
        fail(f"GGUF の重みの型は {'・'.join(GGUF_DTYPES)} のどれかです（指定: {dtype!r}）")
    model_dir, out_path = need_str(req, "model_dir"), need_str(req, "out_path")
    weights_path = os.path.join(model_dir, "model.pt")
    sparse_path = os.path.join(model_dir, "sparse.pt")  # 疎な保存（U280）。密な model.pt が無い時だけ使う（U925）
    if not (os.path.isfile(os.path.join(model_dir, "config.json")) and (os.path.isfile(weights_path) or os.path.isfile(sparse_path))):
        fail("成果物のフォルダに config.json と model.pt（または疎な保存の sparse.pt）がありません（train で作った out_dir を指定してください）")
    parent = os.path.dirname(os.path.abspath(out_path))
    if not os.path.isdir(parent):
        fail("書き出し先のフォルダがありません")
    with open(os.path.join(model_dir, "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    arch = cfg.get("arch")
    try:
        verdict = gguf_support_table.check_writable(arch)  # 対応表で判定（V4105）。書く前・model.pt を読む前に拒否する
    except ValueError:
        verdict = {"ok": False, "reason": "llama.cpp に対応する構造が分からない"}
    if not verdict["ok"]:
        fail(f"GGUF の書き出しは arch が llama の成果物だけです（arch: {arch!r}。{verdict['reason']}）")
    if os.path.isfile(weights_path):
        state = torch.load(weights_path, map_location="cpu", weights_only=True)
    else:
        state = _load_sparse_dense(sparse_path)  # 疎な保存は密な重みに戻してから、下の量子化（dtype）へ渡す（U925）
    merges = load_merges(model_dir, cfg)
    if cfg.get("pre_tokenizer", "none") != "gpt2":
        fail("GGUF の書き出しは GPT-2 形式の区切りで学習した成果物だけです（llama.cpp の既定と合わせるため）")
    table = gpt2_byte_chars()
    tokens = [table[b] for b in range(256)]
    for a, b in merges:
        tokens.append(tokens[a] + tokens[b])
    names = llama_tensor_names(cfg["n_layer"])
    mine_to_theirs = dict(names)
    weights = {}
    for mine, theirs in names:
        if mine not in state:
            fail(f"成果物に重み {mine} がありません")
        weights[theirs] = state[mine]
    d, heads = cfg["d_model"], cfg["n_head"]
    kv_heads = cfg.get("n_kv_head", heads)  # 無い成果物（従来）は多頭注意（U470）
    meta = {
        "general.architecture": "llama",
        "general.name": "open-llm-learner-llama",
        "llama.context_length": ("u32", cfg["context"]),
        "llama.embedding_length": ("u32", d),
        "llama.block_count": ("u32", cfg["n_layer"]),
        "llama.feed_forward_length": ("u32", 4 * d),
        "llama.attention.head_count": ("u32", heads),
        "llama.attention.head_count_kv": ("u32", kv_heads),
        "llama.attention.layer_norm_rms_epsilon": ("f32", 1e-5),
        "llama.rope.dimension_count": ("u32", d // heads),
        "llama.rope.freq_base": ("f32", 10000.0),
        "llama.vocab_size": ("u32", len(tokens)),
        "tokenizer.ggml.model": "gpt2",
        "tokenizer.ggml.pre": "default",
        "tokenizer.ggml.tokens": tokens,
        "tokenizer.ggml.token_type": ("arr_i32", [1] * len(tokens)),
        "tokenizer.ggml.merges": [f"{tokens[a]} {tokens[b]}" for a, b in merges],
    }
    size = write_gguf(out_path, weights, meta, dtype)
    return {"out_path": out_path, "tensors": len(weights),
            "parameters": sum(t.numel() for t in weights.values()), "bytes": size}


# n-gram の op は ngram.py に任せる（torch を使わない経路）
# {"責務":{"compile_check_op":"torch.compile の結果が通常の実行と一致するかを確かめる（op: compile_check）。計測の処理は speedup に置く"},"引数":{"req":"要求"},"戻り値":{"result":"compile_check の結果"}}
def compile_check_op(req):
    import speedup
    return speedup.compile_check(req)


# {"責務":{"int8_export_op":"学習済みの重みを int8 で保存する（op: int8_export）。処理は int8_store に置く"},
#  "引数":{"req":"model_dir（成果物のフォルダ）・out_dir（出力先）"},"戻り値":"int8_store.save の記録",
#  "エラー":"成果物が無い時は入力の誤り"}
def int8_export_op(req):
    import int8_store
    model_dir, out_dir = need_str(req, "model_dir"), need_str(req, "out_dir")
    path = os.path.join(model_dir, "model.pt")
    if not os.path.isfile(path):
        fail("成果物のフォルダに model.pt がありません（密な重みの成果物だけ int8 にできます）")
    state = torch.load(path, map_location="cpu", weights_only=True)
    return int8_store.save(out_dir, state, os.path.getsize(path))


# {"責務":{"tokenize_op":"成果物のフォルダの tokenizer.json で文字列を ID の列にする（op: tokenize）。処理は hf_tokenizer に置く"},
#  "引数":{"req":"model_dir（tokenizer.json のあるフォルダ）と text（文字列）"},"戻り値":{"ids":"ID の列"},
#  "エラー":"tokenizer.json が無い・形式が違う・語彙に無い文字の時は INVALID_INPUT"}
def tokenize_op(req):
    import hf_tokenizer
    model_dir, text = need_str(req, "model_dir"), need_str(req, "text")
    tok = hf_tokenizer.load(os.path.join(model_dir, "tokenizer.json"))
    return {"ids": tok.encode(text)}


# {"責務":{"detokenize_op":"成果物のフォルダの tokenizer.json で ID の列を文字列に戻す（op: detokenize）。処理は hf_tokenizer に置く"},
#  "引数":{"req":"model_dir（tokenizer.json のあるフォルダ）と ids（ID の列）"},"戻り値":{"text":"文字列"},
#  "エラー":"tokenizer.json が無い・形式が違う・ID が語彙に無い時は INVALID_INPUT"}
def detokenize_op(req):
    import hf_tokenizer
    model_dir = need_str(req, "model_dir")
    ids = req.get("ids")
    if not isinstance(ids, list) or not all(isinstance(i, int) and not isinstance(i, bool) for i in ids):
        fail("ids は整数の列で指定してください")
    tok = hf_tokenizer.load(os.path.join(model_dir, "tokenizer.json"))
    return {"text": tok.decode(ids)}


# {"責務":{"tokenizer_roundtrip_op":"tokenizer.json の往復検査を行う（op: tokenizer_roundtrip）。処理は tokenizer_roundtrip に置く"},
#  "処理":["model_dir と dataset を文字列で必須に検査する","tokenizer_roundtrip.check_roundtrip に要求を渡す"],
#  "引数":{"req":"model_dir（tokenizer.json のあるフォルダ・必須）・dataset（UTF-8 のテキストファイル・必須）・max_lines・max_mismatches_reported（省略可）"},
#  "戻り値":{"lines_checked":"検査した行数","mismatches":"不一致の総数","ok":"不一致が 0 件なら true","examples":"先頭の不一致の配列"},
#  "副作用":"読み取りのみ",
#  "エラー":"入力の誤りは INVALID_INPUT（trainer.InputError）"}
def tokenizer_roundtrip_op(req):
    import tokenizer_roundtrip
    need_str(req, "model_dir")
    need_str(req, "dataset")
    return tokenizer_roundtrip.check_roundtrip(req)


# {"責務":{"benchcsv_op":"比較表の結果を CSV ファイルに書き出す（op: benchcsv_export）。処理は benchcsv に置く"},
#  "処理":["path を空でない文字列で必須に検査する","result を辞書で必須に検査する","benchcsv.write_csv で新規のファイルに書く"],
#  "引数":{"req":"result（compare_benchmarks の戻り値・必須）と path（.csv で終わる新規の出力先・必須）"},
#  "戻り値":{"path":"書き出したファイルのパス","rows":"書き出した行数"},
#  "副作用":{"ファイル":"path に新しく書く（既存のファイルは上書きしない）"},
#  "エラー":"入力の誤りや既存のファイルは INVALID_INPUT（trainer.InputError）"}
def benchcsv_op(req):
    import benchcsv
    need_str(req, "path")
    if not isinstance(req.get("result"), dict):
        fail("result は compare_benchmarks の戻り値（辞書）で指定してください")
    return benchcsv.write_csv({"result": req["result"], "path": req["path"]})


def benchmark_history_read_op(req):
    # {"責務":{"benchmark_history_read_op":"成果物の評価の履歴を読み、古い順の記録を返す（読むだけ）"},
    #  "処理":["benchhistory_ops.history_read_op を呼ぶ"],
    #  "引数":{"req":"model_dir（必須）と limit（任意）"},
    #  "戻り値":{"records":"古い順の辞書のリスト"},
    #  "副作用":"読み取りのみ",
    #  "エラー":"入力の誤りは InputError"}
    # 処理の本体は benchhistory_ops にある。ここで読み込みを遅らせ、学習の起動を軽くする。
    import benchhistory_ops
    return benchhistory_ops.history_read_op(req)


# {"責務":{"benchmark_suite_op":"評価のまとめ実行を行い、model_dir があれば評価の履歴へ自動で追記する（op: benchmark_suite）。処理は benchhistory_ops.suite_with_history に置く"},
#  "処理":["benchhistory_ops.suite_with_history を呼ぶ","model_dir が無ければ benchsuite の結果をそのまま返す","model_dir があれば履歴へ追記し、history_path を加えて返す"],
#  "引数":{"req":"benchsuite.benchmark_suite と同じ入力（model_dir は任意。あれば履歴に残す）"},
#  "戻り値":"benchsuite.benchmark_suite の結果。model_dir があった時だけ history_path を加えた辞書",
#  "副作用":"model_dir 指定時は <model_dir>/bench_history.jsonl に1行追記する",
#  "エラー":"入力の誤りは INVALID_INPUT（trainer.InputError）"}
def benchmark_suite_op(req):
    # 評価の履歴の自動追記を経由する（履歴の無い従来の戻り値は suite_with_history がそのまま返す）。
    import benchhistory_ops
    return benchhistory_ops.suite_with_history(req)


# {"責務":{"bench_table_op":"評価の固定表を測る（op: bench_table）。処理は benchtable に置く"},
#  "引数":{"req":"benchtable.bench_table と同じ入力"},"戻り値":"benchtable.bench_table の結果","エラー":"入力の誤りは INVALID_INPUT"}
def bench_table_op(req):
    import benchtable
    return benchtable.bench_table(req)


# {"責務":{"generation_agreement_op":"固定の文頭での生成の再現率と、期待との一致率を測る（op: generation_agreement）。処理は benchtable に置く"},
#  "引数":{"req":"benchtable.generation_agreement と同じ入力"},"戻り値":"benchtable.generation_agreement の結果","エラー":"入力の誤りは INVALID_INPUT"}
def generation_agreement_op(req):
    import benchtable
    return benchtable.generation_agreement(req)


# {"責務":{"inference_speed_op":"推論の速さと出力の一致を測る（op: inference_speed）。計測の処理は speedup に置く"},
#  "引数":{"req":"speedup.bench と同じ入力"},"戻り値":"speedup.bench の結果","エラー":"入力の誤りは InputError"}
def inference_speed_op(req):
    import speedup
    return speedup.bench(req)


# {"責務":{"import_open_weights_op":"オープンウェイトの取り込み（op: import_open_weights）を、循環の読込みを避けて呼ぶ"},
#  "引数":{"req":"open_weights.import_open_weights の入力"},"戻り値":{"result":"取り込んだ成果物の情報"}}
def import_open_weights_op(req):
    import open_weights  # 循環の読込みを避けるため、使う時に読む
    return open_weights.import_open_weights(req)


# {"責務":{"lr_search_op":"学習率の探索（op: lr_search）を、循環の読込みを避けて呼ぶ"},"引数":{"req":"tune.lr_search の入力"},"戻り値":{"result":"探索の表と最良の成果物"}}
def lr_search_op(req):
    import tune  # 循環の読込みを避けるため、使う時に読む
    return tune.lr_search(req)


# {"責務":{"prune_op":"枝刈り（op: prune）を、循環の読込みを避けて呼ぶ"},"引数":{"req":"prune.prune の入力"},"戻り値":{"result":"0 の割合と損失の差"}}
def prune_op(req):
    import prune  # 循環の読込みを避けるため、使う時に読む
    return prune.prune(req)


# {"責務":{"prune_rounds_op":"剪定→回復の複数ラウンド（op: prune_rounds）を、循環の読込みを避けて呼ぶ（U546）"},"引数":{"req":"prune.prune_rounds の入力"},"戻り値":{"result":"ラウンドごとの記録と最後の派生"},"エラー":"入力の誤りは ValueError（入口で INVALID_INPUT になる）"}
def prune_rounds_op(req):
    import prune  # 循環の読込みを避けるため、使う時に読む
    return prune.prune_rounds(req)


# {"責務":{"recycle_cycle_op":"容量の再配分の周期（op: recycle_cycle）を、循環の読込みを避けて呼ぶ（U907）。入力の誤りは InputError にする"},"処理":["要求が辞書かを検査する","recycle.run_cycle を呼ぶ","ValueError（入力の誤り）を InputError に変えて投げ直す"],"引数":{"req":"recycle.run_cycle の入力（model_dir・out_dir・dataset など）"},"戻り値":{"result":"判定（verdict と reason）と損失の記録"},"エラー":{"InputError":"要求が辞書でない時、または run_cycle が入力の誤り（ValueError）を返した時"},"副作用":{"ファイル":"run_cycle と同じ（accept の時だけ out_dir に成果物を残す）"},"補足":["InputError は ValueError の派生なので、ValueError で受ける既存の呼出し元の扱いは変わらない"]}
def recycle_cycle_op(req):
    import recycle  # 循環の読込みを避けるため、使う時に読む
    # 要求が辞書でなければ、run_cycle に渡す前に入力の誤りとして止める
    if not isinstance(req, dict):
        fail("recycle_cycle の要求は辞書で指定してください")
    try:
        return recycle.run_cycle(req)
    except InputError:
        raise
    except ValueError as e:
        # 入力の誤り（dataset の欠落・範囲外の値など）を InputError として返す
        fail(str(e))


# {"責務":{"diffusion_train_op":"拡散の学習（op: diffusion_train）を呼ぶ。入力の誤りは InputError にする（U923）"},"処理":["要求が辞書かを検査する","diffusion_text.train_run を呼ぶ","ValueError（入力の誤り）を InputError に変えて投げ直す"],"引数":{"req":"diffusion_text.train_run の入力（out_dir・tokens・vocab など）"},"戻り値":{"result":"out_dir・arch・steps・損失の記録"},"エラー":{"InputError":"要求が辞書でない時、または train_run が入力の誤り（ValueError）を返した時"},"副作用":{"ファイル":"out_dir に model.pt と config.json を残す"},"補足":["InputError は ValueError の派生なので、ValueError で受ける既存の呼出し元の扱いは変わらない"]}
def diffusion_train_op(req):
    import diffusion_text  # 循環の読込みを避けるため、使う時に読む
    # 要求が辞書でなければ、train_run に渡す前に入力の誤りとして止める
    if not isinstance(req, dict):
        fail("diffusion_train の要求は辞書で指定してください")
    try:
        return diffusion_text.train_run(req)
    except InputError:
        raise
    except ValueError as e:
        # 入力の誤り（tokens の範囲外・構造の不整合など）を InputError として返す
        fail(str(e))


# {"責務":{"diffusion_generate_op":"保存された拡散の成果物からの生成（op: diffusion_generate）を呼ぶ。入力の誤りは InputError にする（U923）"},"処理":["要求が辞書かを検査する","diffusion_text.generate_run を呼ぶ","ValueError（入力の誤り）を InputError に変えて投げ直す"],"引数":{"req":"diffusion_text.generate_run の入力（model_dir・length・steps・vocab）"},"戻り値":{"result":"ids（長さ length の整数のリスト）と length"},"エラー":{"InputError":"要求が辞書でない時、または generate_run が入力の誤り（ValueError）を返した時"},"副作用":"なし（成果物は読むだけ）"}
def diffusion_generate_op(req):
    import diffusion_text  # 循環の読込みを避けるため、使う時に読む
    # 要求が辞書でなければ、generate_run に渡す前に入力の誤りとして止める
    if not isinstance(req, dict):
        fail("diffusion_generate の要求は辞書で指定してください")
    try:
        return diffusion_text.generate_run(req)
    except InputError:
        raise
    except ValueError as e:
        # 入力の誤り（成果物の欠落・arch の違い・長さの超過など）を InputError として返す
        fail(str(e))


# {"責務":{"distill_op":"蒸留（op: distill）を、循環の読込みを避けて呼ぶ"},"引数":{"req":"distill.distill の入力"},"戻り値":{"result":"教師と生徒の損失"}}
def distill_op(req):
    import distill  # 循環の読込みを避けるため、使う時に読む
    return distill.distill(req)


def rules_build_op(req):
    # {"責務":{"rules_build_op":"rules_teach.build_dataset を遅延して呼ぶ（循環の import を避ける）"},"引数":{"req":"要求"},"戻り値":{"result":"build_dataset の結果"}}
    import rules_teach
    return rules_teach.build_dataset(req)


def rules_evaluate_op(req):
    # {"責務":{"rules_evaluate_op":"rules_teach.evaluate を遅延して呼ぶ（循環の import を避ける）"},"引数":{"req":"要求"},"戻り値":{"result":"evaluate の結果"}}
    import rules_teach
    return rules_teach.evaluate(req)


def agent_config_run_op(req):
    # {"責務":{"agent_config_run_op":"agent_config.agent_config_op を遅延して呼ぶ（循環の import を避ける）"},"引数":{"req":"要求"},"戻り値":{"result":"エージェントの結果"}}
    import agent_config
    return agent_config.agent_config_op(req)


# {"責務":{"hardware_check_op":"学習を始めずに、設定がこの PC に入るかを見積もる（op: hardware_check）"},
#  "引数":{"req":"学習の設定（settings と同じ）"},
#  "戻り値":{"fits":"入るか","reason":"入らない理由（入る時 None）","hardware":"detect の結果","estimate_bytes":"必要量の概算","alternatives":"入る小さいプリセットの id"},
#  "副作用":{"ファイル":"なし（学習は始めない）"}}
def hardware_check_op(req):
    cfg = settings(req)
    hw = hardware.detect()
    ok, reason = hardware.check_fits(cfg, hw)
    return {"fits": ok, "reason": reason, "hardware": hw, "estimate_bytes": hardware.estimate_train_bytes(cfg),
            "alternatives": [] if ok else hardware.alternatives(cfg, hw)}


# {"責務":{"time_estimate_op":"数ステップだけ走らせて 1 ステップの時間を測り、total_steps の総時間を概算する（op: time_estimate）"},
#  "引数":{"req":"学習の設定（settings と同じ）と total_steps（1 以上の整数）。measure_steps で計測回数を変えられる（既定 5）"},
#  "戻り値":{"seconds_per_step":"1 ステップの平均秒数","total_seconds":"総時間の概算","note":"概算であることの注記","hardware":"detect の結果","measured_steps":"計測した回数"},
#  "副作用":{"ファイル":"なし（学習の結果も一時フォルダも作らない）"},
#  "エラー":{"InputError":"total_steps が 1 以上の整数でない時"}}
def time_estimate_op(req):
    total = req.get("total_steps")
    if not is_int(total) or total < 1:
        fail("total_steps は 1 以上の整数にしてください")
    measured = req.get("measure_steps", 5)
    sec = timing.measure_step_seconds(req, measured)
    est = timing.estimate_total(sec, total)
    return {"seconds_per_step": sec, "total_seconds": est["total_seconds"], "note": est["note"],
            "hardware": hardware.detect(), "measured_steps": measured}


# {"責務":{"_checked":"U420〜U422 の部品の関数を呼び、部品の入力エラーを InputError に直す"},
#  "引数":{"fn":"呼ぶ関数","err":"部品の例外クラス","req":"要求"},"戻り値":{"result":"fn の戻り値"},"エラー":{"InputError":"err が出た時"}}
def _checked(fn, err, req):
    try:
        return fn(req)
    except err as e:
        fail(str(e))


# {"責務":{"spill_check_op":"退避先の設定を検査し、必要量が上限に収まるかを見積もる（op: spill_check）"},
#  "引数":{"req":"spill_dir（必須）・spill_limit_bytes と学習設定"},"戻り値":{"result":"spill.spill_check の結果"},
#  "副作用":{"ファイル":"確認のための専用サブフォルダを作って直ちに消す"},"エラー":{"InputError":"spill_dir が無い・上限超過など"}}
def spill_check_op(req):
    import spill
    need_str(req, "spill_dir")
    return _checked(lambda r: spill.spill_check(settings(r) | {k: r[k] for k in ("spill_dir", "spill_limit_bytes") if k in r}),
                    spill.SpillError, req)


# {"責務":{"spill_offer_op":"資源の不足と退避先の空きから、退避の提案の有無と文言を返す。何も変えない（op: spill_offer・U949）"},
#  "処理":["学習設定から、必要量の概算（overflow_bytes）を求める","spill_dir の空きを読み、spill_offer.offer に渡す"],
#  "引数":{"req":"学習設定と spill_dir（省略可）"},"戻り値":{"result":"spill_offer.offer の結果"},
#  "副作用":{"ファイル":"なし（空きを読むだけ）"},"エラー":{"InputError":"設定の誤り"}}
def spill_offer_op(req):
    import hardware
    import spill
    import spill_offer
    import user_profile
    cfg = settings(req)
    spill_dir = req.get("spill_dir", "")
    need = spill.overflow_bytes(cfg, hardware.detect())
    return spill_offer.offer({"need_bytes": need}, spill_dir, user_profile.read_free_bytes(spill_dir))


# {"責務":{"spill_choice_op":"利用者の選択（はい・いいえ・あとで）を記録し、はい の時だけ退避の設定を有効にする（op: spill_choice・U949）"},
#  "処理":["choice と出力フォルダ（out_dir）を要求する","提案は要求から改めて求める（クライアントの値を信じない）","spill_offer.record_choice に渡す"],
#  "引数":{"req":"学習設定・spill_dir（省略可）・choice（はい・いいえ・あとで）"},"戻り値":{"result":"spill_offer.record_choice の結果"},
#  "副作用":{"ファイル":"out_dir の spill_offer.json を原子的に書く。はい の時は退避先に確認用のサブフォルダを作って消す"},
#  "エラー":{"InputError":"選択・出力フォルダの誤り、提案が無い時、退避先が使えない時"}}
def spill_choice_op(req):
    import hardware
    import spill
    import spill_offer
    import user_profile
    need_str(req, "choice")
    need_str(req, "out_dir")
    cfg = settings(req)
    spill_dir = req.get("spill_dir", "")
    need = spill.overflow_bytes(cfg, hardware.detect())
    offered = spill_offer.offer({"need_bytes": need}, spill_dir, user_profile.read_free_bytes(spill_dir))
    try:
        return spill_offer.record_choice(req["choice"], cfg["out_dir"], cfg, offered)
    except (spill.SpillError, spill_offer.SpillOfferError) as e:
        fail(str(e))


# {"責務":{"idle_window_check_op":"時間帯と操作の検知から走らせてよいかを判定し、pause_file を操作する（op: idle_window_check）"},
#  "引数":{"req":"enabled（必須・真偽値）と idle_window.idle_window_check の項目"},"戻り値":{"result":"run・reason・pause_action など"},
#  "副作用":{"ファイル":"pause_file を指定した時だけ印を作る・消す"},"エラー":{"InputError":"enabled が無い・時刻の誤りなど"}}
def idle_window_check_op(req):
    import idle_window
    if not isinstance(req.get("enabled"), bool):
        fail("enabled は真偽値で指定してください")
    return _checked(idle_window.idle_window_check, idle_window.IdleWindowError, req)


# {"責務":{"profile_defaults_op":"機器の判定から類型の既定の値を返し、上書きを検査する（op: profile_defaults）"},
#  "引数":{"req":"intent（必須）・oversize・overrides・storage_path"},"戻り値":{"result":"user_profile.profile_defaults の結果"},
#  "副作用":{"ファイル":"なし"},"エラー":{"InputError":"intent や上書きの誤り"}}
def profile_defaults_op(req):
    import user_profile
    return _checked(user_profile.profile_defaults, user_profile.ProfileError, req)


# {"責務":{"_idle_req":"アイドル常駐の op の要求を検査する（U603）"},
#  "引数":{"req":"要求"},"戻り値":{"req":"検査済みの辞書"},"エラー":{"InputError":"辞書でない・空の時"}}
def _idle_req(req):
    if not isinstance(req, dict) or not req:
        fail("要求は空でない JSON のオブジェクトで渡してください")
    return req


# {"責務":{"idle_start_op":"アイドル常駐を始める（op: idle_start。serve の /ops/idle_start と同じ処理）"},
#  "引数":{"req":"interval_seconds・idle_threshold_seconds・idle_cpu_threshold_percent・os_readers（省略可）"},"戻り値":{"result":"常駐の状態（running など）"},
#  "副作用":{"スレッド":"daemon スレッドを 1 本作る"},"エラー":{"InputError":"要求の形や値の誤り"}}
def idle_start_op(req):
    import idle_daemon
    return _checked(idle_daemon.start_from_request, ValueError, _idle_req(req))


# {"責務":{"idle_stop_op":"アイドル常駐を止める（op: idle_stop）"},
#  "引数":{"req":"要求（辞書）"},"戻り値":{"result":"常駐の状態"},"副作用":{"スレッド":"動いていれば止める"},"エラー":{"InputError":"辞書でない・空の時"}}
def idle_stop_op(req):
    import idle_daemon
    _idle_req(req)
    return idle_daemon.stop_default()


# {"責務":{"idle_status_op":"アイドル常駐の今の状態を返す（op: idle_status）"},
#  "引数":{"req":"要求（辞書）"},"戻り値":{"result":"常駐の状態"},"エラー":{"InputError":"辞書でない・空の時"}}
def idle_status_op(req):
    import idle_daemon
    _idle_req(req)
    return idle_daemon.status()


# {"責務":{"_pause_file":"一時停止と再開の op が使う印のパスを決める（U1309）"},
#  "処理":["要求に pause_file が無ければ学習の既定と同じ resources.default_pause_file() を使う","あれば空でない文字列かを確かめる"],
#  "引数":{"req":"要求（辞書。pause_file は省略可）"},"戻り値":{"path":"印のパス（空文字にはしない）"},
#  "エラー":{"InputError":"pause_file が空文字・文字列でない時"}}
def _pause_file(req):
    if "pause_file" not in req:
        return resources.default_pause_file()
    path = req["pause_file"]
    if not isinstance(path, str) or not path:
        fail("pause_file は空でない文字列で指定してください")
    return path


# {"責務":{"_set_pause":"既存の印の操作（idle_window.apply_pause）で印を立てる・外す（U1309）"},
#  "処理":["run が偽なら印の置き場所のフォルダを作ってから印を立て、真なら外す。既に同じ状態なら何もしない","印を作れない時は IdleWindowError か OSError を InputError にする"],
#  "引数":{"path":"印のパス","run":"走らせてよいか（偽で一時停止、真で再開）"},"戻り値":{"action":"created・removed・unchanged"},
#  "エラー":{"InputError":"印を操作できない時"}}
def _set_pause(path, run):
    import idle_window
    try:
        if not run:
            # 既定の印の置き場所（利用者のフォルダ）がまだ無ければ作る。再開のときは作らない
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        return idle_window.apply_pause(path, run)
    except (idle_window.IdleWindowError, OSError) as e:
        fail(str(e))


# {"責務":{"pause_op":"学習の一時停止を要求する（op: pause）。印を立て、実行中の学習は次の反復の境目で保存して止まる"},
#  "処理":["印のパスを決める（省略時は既定の印）","既存の印の操作で印を立てる。既にあれば作らない（何度呼んでも同じ結果）"],
#  "引数":{"req":"要求（辞書。pause_file は省略可）"},
#  "戻り値":{"result":"pause_file・action（created か unchanged）・paused（印が今あるか）"},
#  "副作用":{"ファイル":"印を作る（既にある時は作らない）"},"エラー":{"InputError":"要求の形、または印を作れない時"}}
def pause_op(req):
    path = _pause_file(_idle_req(req))
    action = _set_pause(path, False)
    return {"pause_file": path, "action": action, "paused": resources.pause_requested(path)}


# {"責務":{"resume_op":"一時停止を解いて再開を要求する（op: resume）。印を外すと、次の学習は既存の resume で停止点から続く"},
#  "処理":["印のパスを決める（省略時は既定の印）","既存の印の操作で印を外す。印が無ければ何もせず成功にする"],
#  "引数":{"req":"要求（辞書。pause_file は省略可）"},
#  "戻り値":{"result":"pause_file・action（removed か unchanged）・paused（印が今あるか）"},
#  "副作用":{"ファイル":"印を消す（無い時は何もしない）"},"エラー":{"InputError":"要求の形、または印を操作できない時"}}
def resume_op(req):
    path = _pause_file(_idle_req(req))
    action = _set_pause(path, True)
    return {"pause_file": path, "action": action, "paused": resources.pause_requested(path)}


# {"責務":{"audit_view_op":"監査記録を期間・利用者・操作名で絞って返す（op: audit_view。読むだけ。U1404）"},
#  "処理":["要求の since・until・user・op・limit を取る。無い鍵（と None）は絞らない（limit は既定の件数）","記録の場所は環境変数 OLL_SERVE_AUDIT_LOG（audit_log.TRAIN_AUDIT_ENV）から読む","場所が無ければ空の結果と理由の文を返す","audit_view.view_audit に渡し、AuditError は入力の誤りとして返す"],
#  "引数":{"req":"要求の辞書（since・until・user・op・limit は省略可。鍵が無ければ None と同じ）"},
#  "戻り値":{"result":"records（条件に合う記録のリスト）と reason（場所が無い時の理由の文。あれば None）"},
#  "副作用":{"ファイル":"記録を読むだけ。書き換えない"},
#  "エラー":{"InputError":"要求が辞書でない、条件の形が不正、または記録を読めない時"},
#  "補足":["記録ファイルの場所（絶対パス）は応答に含めない","limit の検査は audit_log.search_records に任せる"]}
def audit_view_op(req):
    if not isinstance(req, dict):
        fail("要求は JSON のオブジェクトで渡してください")
    since = req.get("since")
    until = req.get("until")
    user = req.get("user")
    op = req.get("op")
    limit = req.get("limit")
    if limit is None:
        limit = audit_log.SEARCH_LIMIT_DEFAULT
    path = os.environ.get(audit_log.TRAIN_AUDIT_ENV)
    if not path:
        return {"records": [], "reason": "監査記録の場所（OLL_SERVE_AUDIT_LOG）が設定されていないため、閲覧できる記録がありません"}
    try:
        records = audit_view.view_audit(path, since=since, until=until, user=user, op=op, limit=limit)
    except audit_log.AuditError as e:
        fail(str(e))
    return {"records": records, "reason": None}


# {"責務":{"_stoppable_eval":"評価の op を、停止の登録（run_registered）の中で呼ぶ包みを作る（N307）"},
#  "処理":["要求の model_dir を実行中の宛先として登録する","登録の中で op を呼び、結果をそのまま返す","終わったら（失敗でも）登録を外す（run_registered が行う）"],
#  "引数":{"fn":"包む評価の op（要求を一つ受け取る関数）"},
#  "戻り値":{"包み":"要求を受け取り、登録の中で fn を呼ぶ関数"},
#  "副作用":{"メモリ":"実行中は登録簿に model_dir を載せる"},
#  "エラー":{"ValueError":"同じ model_dir が学習か評価で実行中の時（run_registered が出す）"},
#  "補足":"評価は out_dir を受け取らないので、評価の対象の成果物の場所（model_dir）を停止の宛先にする。POST /ops/stop の out_dir と同じ値で止まる"}
def _stoppable_eval(fn):
    # 包みは要求の model_dir を登録の宛先にして fn を呼ぶ
    def run(req):
        model_dir = req.get("model_dir") if isinstance(req, dict) else None
        with run_stop.run_registered(model_dir):
            return fn(req)
    return run


OPS = {
    "benchmark_history_read": benchmark_history_read_op,
    "idle_start": idle_start_op,
    "audit_view": audit_view_op,
    "profile_export": profile_file.profile_export_op,
    "profile_import": profile_file.profile_import_op,
    "idle_stop": idle_stop_op,
    "idle_status": idle_status_op,
    "pause": pause_op,
    "resume": resume_op,
    "train": train,
    "hardware_check": hardware_check_op,
    "spill_check": spill_check_op,
    "spill_offer": spill_offer_op,
    "spill_choice": spill_choice_op,
    "idle_window_check": idle_window_check_op,
    "profile_defaults": profile_defaults_op,
    "time_estimate": time_estimate_op,
    "inference_speed": inference_speed_op,
    "compile_check": compile_check_op,
    "int8_export": int8_export_op,
    "tokenize": tokenize_op,
    "bench_table": bench_table_op,
    "benchmark_suite": benchmark_suite_op,
    "generation_agreement": generation_agreement_op,
    "detokenize": detokenize_op,
    "tokenizer_roundtrip": tokenizer_roundtrip_op,
    "benchcsv_export": benchcsv_op,
    "generate": generate,
    "evaluate": evaluate,
    "export": export,
    "export_gguf": export_gguf,
    "export_manifest": export_manifest,
    "runtime_generate": runtime_generate,
    "runtime_generate_batch": runtime_generate_batch,
    "runtime_generate_stream": runtime_generate_stream,
    "runtime_determinism": runtime_determinism,
    "runtime_evaluate": runtime_evaluate,
    "task_check": task_check,
    "judgment_predict": judgment_op,
    "judgment_train": judgment_train_op,
    "eval_table": eval_table_op,
    "dataset_check": dataset_check_op,
    "strata_judge": strata_judge_op,
    "strata_evaluate": image_label_op(strata_judge.strata_evaluate),
    "pipeline_run": pipeline_run_op,
    "dataset_map": dataset_map.dataset_map,
    "openai_compat_generate": openai_compat.openai_compat_generate,
    "openai_compat_check": openai_compat.openai_compat_check,
    "openai_compat_eval": openai_compat.openai_compat_eval,
    "strata_image_describe": strata_image.strata_image_describe,
    "preset_list": presets.preset_list,
    "preset_apply": presets.preset_apply,
    "import_open_weights": import_open_weights_op,
    "lr_search": lr_search_op,
    "prune": prune_op,
    "prune_rounds": prune_rounds_op,
    "recycle_cycle": recycle_cycle_op,
    "diffusion_train": diffusion_train_op,  # テキストの拡散の学習（U923）
    "diffusion_generate": diffusion_generate_op,  # 保存した拡散の成果物からの生成（U923）
    "regrowth": regrowth.regrow,
    "postprocess": postprocess.postprocess,
    "rules_build": rules_build_op,
    "rules_evaluate": rules_evaluate_op,
    "agent_config_run": agent_config_run_op,
    "distill": distill_op,
    "openai_image_generate": openai_image.openai_image_generate,
    "runtime_export": runtime_export.runtime_export,
    "image_label_train": image_label_op(image_label.image_label_train),
    "ngram_label_train": image_label_op(ngram_label.ngram_label_train),
    "ngram_label_predict": image_label_op(ngram_label.ngram_label_predict),
    "ngram_label_evaluate": image_label_op(ngram_label.ngram_label_evaluate),
    "text_cnn_label_train": text_cnn_label.text_cnn_label_train,
    "text_cnn_label_predict": text_cnn_label.text_cnn_label_predict,
    "text_cnn_label_evaluate": text_cnn_label.text_cnn_label_evaluate,
    "hybrid_label_train": hybrid_label.hybrid_label_train,
    "hybrid_label_predict": hybrid_label.hybrid_label_predict,
    "hybrid_label_evaluate": hybrid_label.hybrid_label_evaluate,
    "ssm_label_train": ssm_label.ssm_label_train,
    "ssm_label_predict": ssm_label.ssm_label_predict,
    "ssm_label_evaluate": ssm_label.ssm_label_evaluate,
    "package_build": package.package_build,
    "package_run": package.package_run,
    "package_describe": package.package_describe,
    "image_label_predict": image_label_op(image_label.image_label_predict),
    "image_label_evaluate": image_label_op(image_label.image_label_evaluate),
    "image_label_report": image_label_op(image_label.image_label_report),
    "runtime_image_label_predict": runtime_image_label_predict,
    "runtime_judgment_predict": runtime_judgment_predict,
    "runtime_caption": runtime_caption,
    "judgment_report": judgment_report_op,
    "judgment_evaluate": judgment_evaluate_op,
    "judgment_image_predict": judgment_image_predict_op,
    "judgment_image_train": judgment_image_train_op,
    "judgment_image_evaluate": judgment_image_evaluate_op,
    "quantize": quantize_op,
    "judgment_image_report": judgment_image_report_op,
    "img2txt_train": img2txt_train_op,
    "model_fetch": model_fetch.model_fetch_op,
    "img2txt_evaluate": _stoppable_eval(img2txt_evaluate_op),
    "vit_features": vit_features_op,
    "img2txt_generate": img2txt_generate_op,
    "txt2img_request": txt2img_request,
    "txt2img_save": txt2img.txt2img_save,
    "agent_run": agent.agent_run,
    "agent_tools": agent.agent_tools_op,
    "agent_interrupt": agent.agent_interrupt_op,
    "preflight": preflight_op,
    "image_preflight": image_preflight.image_preflight,
    "split_check": split_check.split_check,
    "target_json_check": target_json.target_json_check,
    "contract_check": contract_columns.contract_check,
    "runtime_contract": runtime_contract_op,
    "ngram_train": ngram_train_gated,  # 時間帯の判定つき（W42）。時間帯なしは ngram.ngram_train と同じ
    "rule_build": rule_recipe.rule_build,
    "rule_run": rule_recipe.rule_run,
    "bm25_build": bm25.bm25_build,
    "bm25_search": bm25.bm25_search,
    "composite_run": composite.composite_run,
    "embed_build": embed_search.embed_build,
    "embed_search": embed_search.embed_search,
    "ranker_train": ranker.ranker_train,
    "ranker_rank": ranker.ranker_rank,
    "ranker_evaluate": _stoppable_eval(ranker.ranker_evaluate),
    "ngram_generate": ngram.ngram_generate,
    "ngram_evaluate": ngram.ngram_evaluate,
    "txt2img_train": txt2img.txt2img_train,
    "txt2img_generate": txt2img.txt2img_generate,
    "txt2img_evaluate": txt2img.txt2img_evaluate,
    "ngram_report": ngram.ngram_report,
    "linear_train": linear_text.linear_train,
    "linear_predict": linear_text.linear_predict,
    "linear_evaluate": _stoppable_eval(linear_text.linear_evaluate),
    "linear_report": linear_text.linear_report,
    "text_cnn_train": text_cnn.text_cnn_train,
    "text_cnn_predict": text_cnn.text_cnn_predict,
    "text_cnn_evaluate": text_cnn.text_cnn_evaluate,
    "text_cnn_report": text_cnn.text_cnn_report,
    "crf_train": crf.crf_train,
    "crf_predict": crf.crf_predict,
    "crf_evaluate": _stoppable_eval(crf.crf_evaluate),
    "crf_report": crf.crf_report,
    "ssm_train": ssm.ssm_train,
    "ssm_generate": ssm.ssm_generate,
    "ssm_evaluate": ssm.ssm_evaluate,
    "ssm_report": ssm.ssm_report,
    "seq2seq_train": seq2seq.seq2seq_train,  # 系列→系列の学習（U650）
    "seq2seq_generate": seq2seq.seq2seq_generate,  # 系列→系列の生成（U650）
    "hybrid_train": hybrid.hybrid_train,
    "hybrid_predict": hybrid.hybrid_predict,
    "hybrid_evaluate": hybrid.hybrid_evaluate,
    "hybrid_report": hybrid.hybrid_report,
    "llama_cpp_setup": llama_cpp_setup.llama_cpp_setup_op,  # llama.cpp の導入（U621）。計画は表示のみ、実行は confirm つき
    "llama_cpp_check": llama_check.llama_cpp_check_op,  # llama.cpp が使えるかの確認（U941）。取得はしない
    "runtime_install": runtime_install.runtime_install_op,  # Ollama への取り込みの案内と確認（U951）。コマンドは実行しない
}


# {"責務":{"main":"入力の JSON を読み、op の処理を行い、結果を RESULT 行で出す"},
#  "処理":["引数の JSON を読む","学習系の op は監査へ 開始・成功・失敗 を残す（U701）","op に対応する処理を行う","結果を RESULT: の1行で出す。誤りは標準エラーへ出して終了する"]}
def main():
    try:
        req = json.loads(sys.stdin.read())
        if not isinstance(req, dict):
            fail("入力は JSON のオブジェクトで渡してください")
        # CLI の引数 --window 22-6 は、入力 JSON の run_window（時間帯）へ橋渡しする（W9）。無ければ従来どおり
        argv = sys.argv[1:]
        if "--window" in argv:
            i = argv.index("--window")
            m = re.fullmatch(r"([0-9]{1,2})-([0-9]{1,2})", argv[i + 1]) if i + 1 < len(argv) else None
            if m is None:
                fail("--window は 開始-終了 の時で指定してください（例: --window 22-6）")
            req["run_window"] = {"start": int(m.group(1)), "end": int(m.group(2))}  # 範囲の検査は train の _check_gate_keys が行う
        op = req.get("op")
        if op not in OPS:
            fail("op は train、generate、evaluate、export、export_gguf のどれかにしてください")
        finish = audit_log.begin_op(op)  # 学習系の op だけ監査へ 開始 を残す（U701）。指定が無ければ何もしない
        try:
            result = OPS[op](req)
        except BaseException:
            finish(False)
            raise
        finish(True)
    except Exception as exc:  # 誤りは利用者へ分かる形で返す（Go の MOD が CodedError にする）
        print(f"{type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        sys.exit(1)
    print("RESULT: " + json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
