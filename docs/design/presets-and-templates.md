# Model Preset / Template設計

> 状態: ドラフト
> 最終確認日: 2026-12-04

Status: **draft**

## 1. Presetの目的

利用者がArchitecture詳細を知らなくてもModelを作れるようにします。

PresetはRecipeのDefault Configurationです。

## 2. Preset例

### Tiny Text Classifier
- small encoder;
- CPU-friendly;
- short context.

### Local Code Edit
- structured edit;
- compact context;
- deterministic postprocessor.

### Game Help
- intent + ranking + optional small generator.

### Character LLM
- decoder LLM;
- SFT;
- optional LoRA.

### Local Coding LLM
- code-oriented decoder;
- LoRA;
- Safe Auto.

## 3. Preset != Recipe

Recipe:
> どういうModel/Objectiveか。

Preset:
> そのRecipeの使いやすい初期値。

同じRecipeへ複数Presetを作れます。

## 4. Official / Community

公式Presetも普通のPackage/JSON definitionとして配布します。

Community Presetも同じ形式。

## 5. User Preset

利用者は調整後設定を自分のPresetとして保存できます。

## 6. Hardware-aware Defaults

PresetはResource Preflight後にresolved configを調整可能です。

ただし変更内容は表示・保存します。

## 7. Reproducibility

Preset名だけで再現しません。

Projectにはresolved configも保存します。

Presetが後で更新されても既存Projectの挙動が勝手に変わらないようにします。

## 基底モデルとライセンス

Presetが前提にする基底モデルは、`base_model` に次を書きます。

| 項目 | 必須 | 内容 |
| --- | --- | --- |
| `name` | はい | モデルの名前 |
| `source` | はい | 取得元のURL。分割ファイルの場合は、URLの配列（順番どおりに取得） |
| `license` | はい | ライセンス名（例: Apache-2.0、MIT） |
| `license_url` | いいえ | ライセンス本文のURL |
| `sha256` | いいえ | 取得元ファイルのSHA-256（64桁の16進数）。分割ファイルは取得元と同じ順の配列。取得後に一致を確かめ、違えば取得を失敗させ、途中ファイルを残さない |

考え方:

- 本プロジェクトは、基底モデルを再配布しない。Presetは取得元を示し、インストール用のスクリプトが利用者の環境へ取得する。
- ライセンスは、利用者が確認できるように表示する。ライセンスを満たすかどうかの確認を、本プロジェクトが代行することはしない。
- 利用者は、そのモデルのライセンスに従って使う。

`base_model` はスキーマ（`schemas/model-preset.schema.json`）で定めます。

実装: `tools/strata_adapter/preset_install.py` は、プリセットを検査し、取得先とライセンスを表示します。`--download` を付けた時だけ取得します。既存のファイルは上書きしません。`sha256` があれば、取得しながら一致を確かめます。試験は `tools/strata_adapter/test_preset_install.py` にあり、外部通信をしません。

## 実装状況（用途プリセットの追加）

`core/cmd/mods/train/presets.py` の用途プリセットに、翻訳（translate・translate-fast・translate-careful）、校正（proofread・proofread-fast・proofread-careful）、補足（annotate・annotate-fast・annotate-careful）、検索（search-fast・search-standard・search-careful）、判断（judgment-fast・judgment-standard・judgment-careful）の各3件を追加しました。いずれも既存の学習規則（rule-quick・rule-standard・rule-careful）と組み合わせて `trainer.settings` の検査を通り、各用途の steps は 試す < 標準 < 慎重 の順です。試験は `core/cmd/mods/train/test_presets.py` です。

実装（U1440）: 設計書の Preset 例のうち、Local Code Edit（`code-edit`・系列→系列）、Game Help（`game-help`・小さな LSTM）、Local Coding LLM（`coding-lora`・LoRA 付きのコード向けの土台）を `presets.py` に足しました。試験は `test_presets.py` の 2 件、既存の全組み合わせの試験で確かめています。

## 学習規則の説明（U1405）

- `preset_list` の応答の規則の各項目に、`description`（learn_rule_text の一文）を入れる。知らない規則名は空の文字列になる。
- 学習画面では、`gui/learn/app.js` が `rule-desc` へ説明を出す。ただし、規則（試す・標準・慎重）を選ぶ欄は、まだ画面に無い。現状の `t-lr-mode` は学習率の決め方（manual・auto）で、規則の id とは別物のため、説明は出ない。規則の選択欄は、作業表の U1410 で足す。

学習画面に学習規則（試す・標準・慎重）の選択欄（t-rule）を足しました（U1410）。選択肢は preset_list の rules から作り、選んだ規則の id は rule の鍵で学習の要求に入れます。説明は選んだ時に rule-desc へ出します。学習率の決め方（t-lr-mode）とは別の欄です。

学習の入口（trainer.train）は、要求に rule（学習規則の名前）があり recipe が無い時、規則の settings を既定にした recipe（id は rule: に規則の id を付けたもの）を作って既存の経路へ渡します（U1411）。req に同じ鍵（steps・lr など）の値があれば、その値が規則より優先されます。rule が無い時は従来どおりで、recipe と rule の両方がある時は recipe を使い rule は無視します。未知の rule は入力の誤り（InputError）になり、学習は始まりません。
