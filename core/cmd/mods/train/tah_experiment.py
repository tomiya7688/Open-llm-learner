#!/usr/bin/env python3
# TAH の CPU 実験（設計書 3 節 H1・H2、5 節の評価計画）。ランダム順と易しい順の学習を同じ条件で行い、末尾 20% の文書で検証損失を求めて比べる。外部への通信はしない。ファイルへの書き出しは --out で受けた先だけ。標準ライブラリと torch だけを使い、GPU は使わない。
# 判断: 語彙は文字単位とし、与えられた文書の文字の集合をソートして作る（並びを固定して再現できるようにする）
# 判断: 文書は先頭から 64 文字までを使う（CPU の小さい実験で時間を抑えるため）
# 判断: 検証用は末尾 20% の文書（端数は切り上げ、学習用が 1 件以上残るように調整する）。一件ずつ損失を求め、その平均を最終の検証損失とする
# 判断: 学習は Adam（学習率 0.001）で、一ステップに文書一件を使う（バッチ 1）
# 判断: 易しい順の段階数は 3 とし、ステップ s の段階は s × 3 ÷ 総ステップ（上限 2）で決める。段階が進むほど使う文書を広げる
# 判断: ランダム順の条件は、段階によらず学習用の全文書から一件ずつ選ぶ
# 判断: 既定値（ステップ 200、dim 32、頭 2、頭の次元 16、配置 "MMMW MMMG"、窓 16）は設計書に具体値が無いため、小さい CPU 実験の既定として置く
# 判断: H2 の差は compare(easy_first, shuffled) とし、diff_mean が負なら易しい順の損失が小さいことを示す
# 判断: 既定の文書は利用者の文章を想定した短い日本語と英語の混在の 12 件とする（外部の大きいデータは使わない）

import argparse
import json
import random
import sys

import torch

from tah_curriculum_order import order_by_difficulty, stage_plan
from tah_model import TahLM
from tah_seed_stats import compare, summarize

_CONDITIONS = ("shuffled", "easy_first")
_MAX_CHARS = 64
_VAL_PERCENT = 20
_STAGES = 3
_LR = 0.001
DEFAULT_STEPS = 200
DEFAULT_DIM = 32
DEFAULT_HEADS = 2
DEFAULT_HEAD_DIM = 16
DEFAULT_PATTERN = "MMMW MMMG"
DEFAULT_WINDOW = 16

# 既定の文書（利用者の文章を想定した短い日本語と英語の混在）
DEFAULT_CORPUS = (
    "今日は天気がいいので、散歩に行きました。",
    "I like to read books in the evening.",
    "Pythonでデータを集計するスクリプトを書いた。",
    "The model learns patterns from short documents.",
    "朝ごはんにパンと卵を食べました。",
    "Please save the file before you close the editor.",
    "学習の結果は表にまとめて、次の会議で共有する。",
    "Small models benefit from simple sentences first.",
    "駅までの道は、川沿いを歩くと分かりやすい。",
    "We measure the loss on held-out text.",
    "部屋の電気を消してから寝ます。",
    "Each run uses a fixed random seed.",
)


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_check_texts":"文書の列が二件以上の文字列で、どの文書も二文字以上あるか確かめる"},
#  "処理":["列と要素の型を確かめる","件数が 2 件未満なら拒否する","先頭 64 文字の長さが 2 未満の文書を拒否する"],
#  "引数":{"texts":"確かめる文書の列"},
#  "戻り値":"なし（不正なら例外を送出する）",
#  "エラー":["列でない、または要素が文字列でないときは TypeError","件数が 2 件未満、または文字数が 2 未満の文書があるときは ValueError"],
#  "副作用":"なし",
#  "補足":["学習用と検証用に分けるため、最低 2 件必要"]}
def _check_texts(texts):
    if not isinstance(texts, (list, tuple)):
        raise TypeError("texts は文字列の列（list または tuple）で指定してください")
    for text in texts:
        if not isinstance(text, str):
            raise TypeError("texts の各要素は文字列で指定してください")
    if len(texts) < 2:
        raise ValueError("texts は 2 件以上の文書で指定してください")
    for text in texts:
        if len(text[:_MAX_CHARS]) < 2:
            raise ValueError("どの文書も 2 文字以上にしてください")


# {"責務":{"check_seeds":"シードの列が空でない整数の列であるか確かめる"},
#  "引数":{"seeds":"確かめるシードの列"},
#  "戻り値":"なし（不正なら例外を送出する）",
#  "エラー":["列でない、または要素が整数（bool を除く）でないときは TypeError","空の列のときは ValueError"],
#  "副作用":"なし"}
def check_seeds(seeds):
    if not isinstance(seeds, (list, tuple)):
        raise TypeError("seeds は整数の列（list または tuple）で指定してください")
    for seed in seeds:
        if not _is_int(seed):
            raise TypeError("seeds の各要素は整数で指定してください")
    if len(seeds) == 0:
        raise ValueError("seeds が空です。少なくとも 1 つのシードを指定してください")


# {"責務":{"_split":"文書を学習用と検証用に分ける（末尾 20% を検証用にし、学習用は 1 件以上残す）"},
#  "処理":["末尾 20% の件数を切り上げで求める","1 件以上かつ学習用が 1 件以上残る件数に収める","先頭側を学習用、末尾側を検証用にする"],
#  "引数":{"texts":"確かめ済みの文書の列（2 件以上）"},
#  "戻り値":{"train":"学習用の文書の列","val":"検証用の文書の列"},
#  "副作用":"なし"}
def _split(texts):
    n_val = -(-len(texts) * _VAL_PERCENT // 100)
    n_val = min(max(1, n_val), len(texts) - 1)
    return {"train": list(texts[:-n_val]), "val": list(texts[-n_val:])}


# {"責務":{"build_vocab":"文書の文字の集合から、文字と ID の対応（ソート済み）を作る"},
#  "処理":["各文書の先頭 64 文字を集める","重複を除いてソートする","文字に 0 からの ID を振る"],
#  "引数":{"texts":"文字列の列"},
#  "戻り値":"文字から ID への辞書",
#  "副作用":"なし",
#  "補足":["並びをソートで固定するため、同じ文書の集合からは同じ対応になる"]}
def build_vocab(texts):
    chars = sorted(set("".join(text[:_MAX_CHARS] for text in texts)))
    return {ch: i for i, ch in enumerate(chars)}


# {"責務":{"_make_pools":"条件に応じて、段階ごとに学習で使ってよい文書の添字の列を作る"},
#  "処理":["ランダム順なら、どの段階も全文書の添字を使う","易しい順なら、易しさの順を段階に分けて累積で広げる"],
#  "引数":{"condition":"shuffled か easy_first","train":"学習用の文書の列（1 件以上）"},
#  "戻り値":"段階ごとの添字の列の列（段階数は _STAGES）",
#  "副作用":"なし",
#  "エラー":"易しさの測定で文書が使えないときは ValueError"}
def _make_pools(condition, train):
    all_indices = list(range(len(train)))
    if condition == "shuffled":
        return [all_indices for _ in range(_STAGES)]
    order = order_by_difficulty(train)["order"]
    return stage_plan(order, _STAGES)["stages"]


# {"責務":{"_val_loss":"検証用の各文書の損失を求め、その平均を返す"},
#  "処理":["評価モードにして勾配を止める","文書ごとに次のトークン予測の損失を求める","損失の平均を返す"],
#  "引数":{"model":"学習済みの TahLM","val_ids":"検証用の文書のトークン ID の列"},
#  "戻り値":"検証損失の平均（浮動小数点数）",
#  "副作用":"model を評価モードにする"}
def _val_loss(model, val_ids):
    model.eval()
    total = 0.0
    with torch.no_grad():
        for doc in val_ids:
            ids = torch.tensor([doc], dtype=torch.long)
            total += float(model.loss(ids))
    return total / len(val_ids)


# {"責務":{"run_condition":"一つの条件とシードで TahLM を学習し、末尾 20% の文書の検証損失を返す"},
#  "処理":["条件・文書・引数を確かめる","文書を学習用と検証用に分け、文字の語彙を作る","条件に応じた段階の添字の列を作る","シードを固定して TahLM と Adam を作る","ステップごとに段階の中から文書を一件選んで一回更新する","検証用の損失の平均を求めて返す"],
#  "引数":{"texts":"文字列の列（2 件以上）","condition":"shuffled（ランダム順）か easy_first（易しい順）","seed":"乱数のシード（整数）","steps":"学習のステップ数（1 以上）","dim":"モデルの次元","heads":"頭の数","head_dim":"頭の次元","pattern":"層の配置の文字列（例 \"MMMW MMMG\"）","window":"W 層の窓の大きさ"},
#  "戻り値":{"final_val_loss":"検証損失の平均","steps":"実行したステップ数"},
#  "副作用":"torch の乱数シードを設定する（同じプロセス内の他の乱数にも影響する）",
#  "エラー":["condition が二つのどちらでもないときは ValueError","texts・seed・steps が不正なときは各検査が例外を送出する","TahLM の引数が不正なときは TahLM が例外を送出する"],
#  "補足":["CPU のみで動き、GPU は使わない"]}
def run_condition(texts, condition, seed, steps, dim, heads, head_dim, pattern, window):
    if condition not in _CONDITIONS:
        raise ValueError("condition は shuffled か easy_first のどちらかで指定してください")
    _check_texts(texts)
    if not _is_int(seed):
        raise ValueError("seed は整数で指定してください")
    if not _is_int(steps) or steps < 1:
        raise ValueError("steps は 1 以上の整数で指定してください")

    split = _split(texts)
    vocab = build_vocab(texts)
    train_ids = [[vocab[ch] for ch in text[:_MAX_CHARS]] for text in split["train"]]
    val_ids = [[vocab[ch] for ch in text[:_MAX_CHARS]] for text in split["val"]]
    pools = _make_pools(condition, split["train"])

    torch.manual_seed(seed)
    rng = random.Random(seed)
    model = TahLM(len(vocab), dim, heads, head_dim, pattern, window)
    optimizer = torch.optim.Adam(model.parameters(), lr=_LR)

    model.train()
    for step in range(steps):
        # 段階は学習の進み具合で決め、後の段階ほど広い文書の集合を使う
        stage = min(_STAGES - 1, step * _STAGES // steps)
        index = rng.choice(pools[stage])
        ids = torch.tensor([train_ids[index]], dtype=torch.long)
        loss = model.loss(ids)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

    return {"final_val_loss": _val_loss(model, val_ids), "steps": steps}


# {"責務":{"compare_conditions":"両条件を各シードで学習し、要約と差（H2 の比較）を返す"},
#  "処理":["シードの列を確かめる","各シードで shuffled と easy_first を実行し、検証損失を集める","両条件を summarize で要約する","easy_first と shuffled を compare で比べる"],
#  "引数":{"texts":"文字列の列","seeds":"シードの列（空でない整数の列）","steps":"学習のステップ数","dim":"モデルの次元","heads":"頭の数","head_dim":"頭の次元","pattern":"層の配置の文字列","window":"W 層の窓の大きさ"},
#  "戻り値":{"shuffled":"ランダム順の要約（summarize の戻り値）","easy_first":"易しい順の要約","difference":"compare(easy_first, shuffled) の結果。diff_mean が負なら易しい順の損失が小さい"},
#  "副作用":"torch の乱数シードを実行のたびに設定する",
#  "エラー":"run_condition と同じ例外を送出する"}
def compare_conditions(texts, seeds, steps=DEFAULT_STEPS, dim=DEFAULT_DIM, heads=DEFAULT_HEADS,
                       head_dim=DEFAULT_HEAD_DIM, pattern=DEFAULT_PATTERN, window=DEFAULT_WINDOW):
    check_seeds(seeds)
    losses = {condition: [] for condition in _CONDITIONS}
    for seed in seeds:
        for condition in _CONDITIONS:
            result = run_condition(texts, condition, seed, steps, dim, heads, head_dim, pattern, window)
            losses[condition].append(result["final_val_loss"])

    return {
        "shuffled": summarize(losses["shuffled"]),
        "easy_first": summarize(losses["easy_first"]),
        "difference": compare(losses["easy_first"], losses["shuffled"]),
    }


# {"責務":{"load_corpus":"テキストファイルを読み、空でない行を一文書ずつの列として返す"},
#  "処理":["UTF-8 で開き、行ごとに前後の空白を取る","空の行を除く"],
#  "引数":{"path":"読み込むファイルのパス（1 行 1 文書）"},
#  "戻り値":"文書の列（list）",
#  "副作用":"ファイルを読む（書き出しはしない）",
#  "エラー":"ファイルが無い、または読めないときは OSError"}
def load_corpus(path):
    texts = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                texts.append(line)
    return texts


# {"責務":{"_parse_seeds":"カンマ区切りの文字列をシードの整数の列にする"},
#  "引数":{"text":"例 \"0,1,2\""},
#  "戻り値":"整数の列（list）",
#  "エラー":"整数に直せない要素があるときは argparse のエラーになる（ValueError を送出する）"}
def _parse_seeds(text):
    seeds = [int(part) for part in text.split(",") if part.strip() != ""]
    if not seeds:
        raise ValueError("seeds は 1 つ以上の整数を指定してください")
    return seeds


# {"責務":{"build_parser":"main が受け付けるコマンド引数の定義を作る"},
#  "処理":["--out（既定は標準出力）、--seeds、--steps を定義する","モデルの設定と文書の入力を定義する"],
#  "引数":"なし",
#  "戻り値":"argparse.ArgumentParser",
#  "副作用":"なし"}
def build_parser():
    parser = argparse.ArgumentParser(description="TAH の易しい順とランダム順の学習を比べる CPU 実験")
    parser.add_argument("--out", default=None, help="結果の JSON を書き出すファイル（省略時は標準出力）")
    parser.add_argument("--seeds", type=_parse_seeds, default=[0, 1], help="カンマ区切りのシード（既定 0,1）")
    parser.add_argument("--steps", type=int, default=DEFAULT_STEPS, help="学習のステップ数")
    parser.add_argument("--dim", type=int, default=DEFAULT_DIM, help="モデルの次元")
    parser.add_argument("--heads", type=int, default=DEFAULT_HEADS, help="頭の数")
    parser.add_argument("--head-dim", type=int, default=DEFAULT_HEAD_DIM, help="頭の次元")
    parser.add_argument("--pattern", default=DEFAULT_PATTERN, help="層の配置（例 \"MMMW MMMG\"）")
    parser.add_argument("--window", type=int, default=DEFAULT_WINDOW, help="W 層の窓の大きさ")
    parser.add_argument("--corpus", default=None, help="読み込む文書のファイル（1 行 1 文書。省略時は既定の文書）")
    return parser


# {"責務":{"main":"コマンド引数を読み、両条件を比べて結果を JSON にする"},
#  "処理":["引数を読む","文書を既定またはファイルから用意する","compare_conditions で比べる","設定と結果を一つの辞書にまとめ、JSON にする","--out があればそのファイルに書き、無ければ標準出力に出す"],
#  "引数":{"argv":"コマンド引数の列（sys.argv[1:] の形）"},
#  "戻り値":"書き出した内容の辞書（設定と結果）",
#  "副作用":"--out で指定されたファイルに書く。指定が無ければ標準出力に書く",
#  "エラー":"引数や文書が不正なときは argparse または run_condition が例外を送出する"}
def main(argv):
    args = build_parser().parse_args(argv)
    texts = load_corpus(args.corpus) if args.corpus else list(DEFAULT_CORPUS)

    result = compare_conditions(
        texts, args.seeds, steps=args.steps, dim=args.dim, heads=args.heads,
        head_dim=args.head_dim, pattern=args.pattern, window=args.window,
    )
    payload = {
        "設定": {
            "seeds": args.seeds, "steps": args.steps, "dim": args.dim,
            "heads": args.heads, "head_dim": args.head_dim,
            "pattern": args.pattern, "window": args.window, "文書数": len(texts),
        },
        "結果": result,
    }

    text = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    else:
        print(text)
    return payload


if __name__ == "__main__":
    main(sys.argv[1:])
