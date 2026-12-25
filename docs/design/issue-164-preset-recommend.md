# Issue #164: ハードウェアと目的から言語処理プリセットを推薦する

## 要約

この設計は、RAM と VRAM の容量と利用目的の組から、言語処理のプリセット名を推薦する純粋な計算を定めます。
実装は `core/cmd/mods/train/preset_recommend_hw.py` の `recommend` と `preset_table` です。
外部接続・ファイル入出力は行いません。
推薦の結果は、プリセット名・理由の文・警告の一覧の三つです。
試験は `core/cmd/mods/train/test_preset_recommend_hw.py` の unittest で行います。
既存の `core/cmd/mods/train/preset_recommend.py` は変更しません。
画面への接続と既存モジュールとの統合は、この作業単位では行いません。

## 目的

利用者が自分の計算機の容量と使いたい目的を入れると、最初に使うプリセットを迷わず選べるようにします。
容量が少ない環境で大きすぎるプリセットを選ぶと、読み込みや学習が失敗したり極端に遅くなったりします。
そのため、容量の区分ごとに無理のない候補を決め、目的ごとに名前を固定します。

## 対象（Issue #164）

Issue #164 は「ハードウェアと目的から言語処理のプリセットを推薦する」ことを求めています。
この単位では次の範囲を対象にします。

- 容量の区分（小・中・大）の判定
- 目的（対話・翻訳・校正・検索・小さいモデルの学習）ごとの推薦表
- 警告（メモリ不足・学習時の GPU メモリ不足）の判定
- 理由の文の生成
- 不正な入力の拒否

対象外は次のとおりです。

- 画面（UI）からの入力と表示
- 既存の `preset_recommend.py`（区分と目的の別の API を使う）との統合
- 実際の計算機の容量の自動取得

## 仕様

### 入力

| 引数 | 型 | 条件 |
|---|---|---|
| `ram_gb` | 数（int または float） | 0 以上の有限な数 |
| `vram_gb` | 数（int または float） | 0 以上の有限な数 |
| `goal` | str | `GOALS` のいずれか |

`GOALS` は `("chat", "translate", "proofread", "search", "train_small")` の順の組です。

以下の入力は `ValueError` になります（メッセージは日本語です）。

- bool（`True` や `False`）
- 数でない値（文字列や `None` など）
- NaN と無限大
- 負の値
- `GOALS` に無い目的

### 容量の区分

区分は `max(ram_gb, vram_gb)` で決めます。
GPU だけ大きい環境や、メモリだけ大きい環境も候補に入れるためです。

| 区分 | 条件 | 内部名 |
|---|---|---|
| 小規模 | 8 GB 未満 | `small` |
| 中規模 | 8 GB 以上 32 GB 未満 | `medium` |
| 大規模 | 32 GB 以上 | `large` |

境界値は、8 GB ちょうどが中規模、32 GB ちょうどが大規模になります。

### 推薦表

| 目的 | 小規模 | 中規模 | 大規模 |
|---|---|---|---|
| `chat`（対話） | `chat_small` | `chat_medium` | `chat_large` |
| `translate`（翻訳） | `translate_small` | `translate_medium` | `translate_medium` |
| `proofread`（校正） | `proofread_small` | `proofread_medium` | `proofread_medium` |
| `search`（検索） | `search_index` | `search_index` | `search_index` |
| `train_small`（小さいモデルの学習） | `train_small_offload` | `train_small_full` | `train_small_full` |

学習の目的だけは区分ではなく `vram_gb` で選びます。
`vram_gb` が 16 GB 未満ならオフロード版（`train_small_offload`）、16 GB 以上なら通常版（`train_small_full`）です。
学習はメモリを使い切りやすいため、GPU メモリの量で決めます。

### 警告

警告は推薦の結果を変えず、注意を伝えるためだけに付けます。

- `ram_gb` が 4 GB 未満の時（どの目的でも）:
  「メモリが 4 GB より少ないため、読み込みが遅くなる可能性があります。」
- 目的が `train_small` で `vram_gb` が 8 GB 未満の時:
  「GPU メモリが少ないため、学習は時間がかかります。」

両方の条件を満たす時は、上の RAM の警告が先に並びます。
条件を満たさない時は空の一覧です。

### 戻り値

`recommend` は次の鍵を持つ辞書を返します。

- `preset`: 推薦するプリセット名（str）
- `reason`: 区分と目的を名前で示す日本語の文（str）
- `warnings`: 警告文の一覧（list[str]、無い時は空）

理由の文は「RAM ○ GB・VRAM ○ GB は○○規模の区分です。目的「○○」に合わせて ○○ を推薦します。」の形です。

### 推薦表の取得

`preset_table()` は、目的から取りうるプリセット名の一覧への辞書を返します。
一覧は区分の順（小・中・大）に並べ、同じ名前は一度だけ入れます。
返り値は内部の表の複写なので、呼び出し側が書き換えても内部の表は変わりません。

### 関数の作り

- 入出力を持たない純粋関数です。
- 戻り値は呼び出しごとに新しい辞書と list です。
- 各関数の宣言の直前に、日本語の JSON 風コメントを書きます（`json-like-comment` の規則に従います）。

## 試験

試験は `core/cmd/mods/train/test_preset_recommend_hw.py` にあり、21 件のケースで構成します。

| 観点 | 件数の目安 | 内容 |
|---|---|---|
| 目的と区分 | 7 | 対話・翻訳・校正・検索・学習の区分と境界 |
| 学習のオフロード | 2 | VRAM 15.9 GB と 16 GB の境界 |
| 警告 | 4 | RAM 3.9 GB と 4 GB、学習の VRAM 7.9 GB と 8 GB、警告の順 |
| 戻り値と理由 | 2 | 鍵の集合、理由の文に区分と目的の名前が入ること |
| 不正入力 | 5 | 目的、負の値、bool、NaN と無限大、文字列 |
| 推薦表 | 3 | 全目的の網羅、候補の内容、返り値の複写 |

実行は次のとおりです。

```
cd core/cmd/mods/train && python3 -m unittest test_preset_recommend_hw -q
cd core/cmd/mods/train && python3 -m py_compile preset_recommend_hw.py
cd core/cmd/mods/train && python3 -m unittest test_preset_recommend test_wire_preset_recommend -q
```

最後の行は既存の試験です。
この作業単位で既存の `preset_recommend.py` と試験を変更していないため、同じ結果になることを確かめます。

## 既存の preset_recommend.py について

`core/cmd/mods/train/preset_recommend.py` と `core/cmd/mods/train/test_preset_recommend.py` は既にあり、別の API（区分と目的の組から `recommend_preset` を返す形）を他のファイルが使っています。
この作業では、これらのファイルを変更しません。
新しいモジュール `preset_recommend_hw.py` は、関数名の衝突を避けるため `recommend` を別名で持ちます。
両者の統合は、画面への接続と合わせて後の作業単位で判断します。

## 未対応

- 画面への接続: 利用者が容量と目的を入力し、推薦を表示する画面はこの単位では作りません。
- 既存モジュールとの統合: `preset_recommend.py` との API の統一や、どちらを正とするかの決定は行いません。
- 容量の自動取得: 計算機の RAM と VRAM を読み取る処理は含みません。利用者または呼び出し側が値を渡します。
- 推薦表の内容の検証: 各プリセットが実際に動くかは、プリセット本体の試験で確かめる範囲です。この設計では名前の対応だけを定めます。
- 区分の境界の調整: 8 GB と 32 GB、16 GB の境界は初版の値です。実機での計測に基づく見直しは、別の Issue で扱います。
