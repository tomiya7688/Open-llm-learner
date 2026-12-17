# Tomiya Language Neo: 手法オーケストレーション

> 目的: Transformer に限らず、複数の言語モデル手法（TAH・状態空間・N-gram・未検証の新手法など）を、利用者の資源に応じて組み合わせて学習・配信できる基盤を定める。
> 状態: 草案
> 最終確認日: 2026-12-17
> 関連: [Method Provider Contract](method-provider-contract.md)、[手法選択マトリクス](method-selection-matrix.md)、[Method / Recipe Resolution](method-recipe-resolution.md)、[アプリ純正の言語モデルRuntime](runtime-native.md)、[TAH（Tomiya Adaptive Hybrid）](tah-adaptive-hybrid.md)

## 要約

Tomiya Language Neo は、単一の手法ではなく「手法を組み合わせる仕組み」である。手法は Method Provider として登録し、層の配置・予算・資源の階層（VRAM / RAM / ストレージ / CPU）に応じて、組み立て順と退避先を決める。利用者の大半は一般の PC（VRAM 8〜16GB 程度、RAM 不足の場合あり）を想定し、データセンター向けの構成も同じ契約で扱えるようにする。純正 Runtime は、選ばれた手法だけを速く動かすよう共同設計する。

未検証の手法（富士通 PHOTON など）は、一次情報を確かめるまで「候補」とし、本採用の条件を満たすまで既定の組み合わせに入れない。

## 1. 目的と利用者

| 利用者の資源 | 想定 | 必要な動き |
| --- | --- | --- |
| VRAM あり（16〜24GB）、RAM あり | 一般のゲーミング PC | GPU で学習、余りの時間帯に実行、VRAM 不足時は RAM へ退避 |
| VRAM 小（8GB 以下）、RAM 十分 | 一般の PC | 層単位で VRAM と RAM を往復（オフロード）、遅くても完走 |
| VRAM も RAM も少ない | 古い PC、ノート | ストレージを使い、層を 1 つずつ読む。学習は小規模手法に寄せる |
| GPU なし | CPU のみ | 小規模手法（N-gram・小さな TAH）。時間がかかっても止めずに再開 |
| データセンター | 大規模 | 同じ契約で大きな構成を指定。オフロードは補助 |

## 2. 構成要素

1. **手法の登録（Method Provider）**: 手法ごとに、入出力・必要な資源・層の種類・試験の基準を宣言する。既存の契約に従う。
2. **組み立て（Composition）**: 層の並びを「手法の列」として表す。例: `MMMW MMMG`（TAH）、`SSSA`（状態空間と注意の混成）。組み合わせは次の規則で検査する。
   - 隣り合う層の隠れ次元と形式が一致すること。
   - 手法ごとの KV 状態（固定長・可変長）の種類を層ごとに記録し、合計の状態量を予算と照らす。
   - 検査に通らない組み立ては、理由付きで拒否する（黙って縮めない）。
3. **資源計画（Resource Plan）**: 予算（VRAM・RAM・ストレージ・時間帯）と組み立てから、層の配置先（VRAM／RAM／ストレージ）、退避の順番、同時に動かす量を決める。
4. **退避（Offload）**: 層単位で退避する。優先順は「次に使う層を VRAM に残す」「使い終わった層を RAM へ」「RAM も不足ならストレージへ」。ストレージへの退避は層の連番シャードを使う（[層の連番シャード保存](layer-shards.md)）。
5. **実行枠（Time and Load Policy）**: 時間帯の枠と、CPU・GPU の使用上限（例: 応答中は CPU を 1 コアに絞る、GPU を全部使う）。学習は中断しても、チェックポイントから再開できること。
6. **純正 Runtime の共同設計**: 選ばれた手法ごとに、純正 Runtime の生成経路を用意する。手法の能力は [Runtime Capability Contract](runtime-capability-contracts.md) で宣言する。

## 3. 手法の組み合わせ方

- **層の混成**: TAH の M 層（線形メモリ）と G 層（全体注意）を混ぜる、既存の方式。
- **段階の混成**: 前段で軽い手法（N-gram など）が候補を出し、後段で重い手法が選ぶ。
- **草案と検証**: 小さい手法が候補を出し、大きい手法が検証する（投機的な生成）。検証の結果を、正しさの基準とする。
- **未検証の手法**: 候補の段階では、組み立ての規則だけを宣言する。実装は一次情報で仕様を確かめてから行う。

## 4. 評価

- 比較は同じパラメータ数、同じデータ、同じ学習量で行う（[TAH の評価方針](tah-adaptive-hybrid.md) に従う）。
- 資源の評価: 最大 VRAM・RAM、1 ステップの時間、応答の遅さ（トークン毎秒）、退避の回数。
- 判定は、反証の基準を先に決めてから測る。

## 5. 未決定の判断（作者が決めた値）

- 退避の単位は層。ワンステップの途中では退避しない。
- 組み立ての検査に通らない場合は拒否する（自動で縮めない）。
- 未検証の手法は既定の組み合わせに入れない。

## 6. 段階計画

| 段階 | 内容 | 完了の条件 |
| --- | --- | --- |
| 1 | 組み立ての検査、資源計画の純粋な関数 | 試験が通る。拒否の理由が返る |
| 2 | 退避の順番と実行枠の純粋な関数 | 予算ごとの配置が決まる。時間帯の枠が守られる |
| 3 | 実モデルへの接続（層の読み書き、チェックポイント） | 再開後の結果が一致する |
| 4 | 純正 Runtime の生成経路 | 生成と評価が動く |
| 5 | 未検証の手法の一次情報の確認、登録 | 仕様を確かめてから登録する |

## 7. 段階 2 と 3 の残り（第二単位）

段階 1 と 2 の純粋な関数（組み立て・配置・退避の順・実行枠）に続き、次を純粋な関数として作る。実モデルへの接続は、これらの関数の出力を使う。

- **計画の組み立て**: 資源の階層・組み立て・配置を一つの計画にまとめる（build_plan）。予算を超える計画は拒否する。
- **退避と先読み**: 層の使用順から、読込と退避の予定を作る（offload_schedule、prefetch_plan）。
- **実行枠の計画**: 一日の時間帯の枠から、使える時間と一回の実行の歩数を決める（run_window_plan、window_budget、step_schedule）。
- **チェックポイント**: 保存する数と容量の上限で、どれを残すか決める（checkpoint_keep）。容量を見積もる（checkpoint_size）。
- **再開の検査**: 組み立ての署名で、再開できるかを確かめる（signature、resume_check。層の並びは順序を保つ。層の順は構造に効くため）。
- **資源の余裕**: 余裕（既定 0.85）を残して収まるかを判定する（mem_fit）。CPU の使用、GPU の譲り（gpu_yield、cpu_pin）。
- **評価**: 平均と標準偏差、結果の表、基準との判定（stats、eval_gate、report_table）。
- **設定と説明**: 設定の検査と既定値（config_io）、モデルカードの材料（model_card）、ログで秘密を隠す（secret_mask）、CLI の引数（cli_args）、問題の説明文（error_text）。

## 8. 段階 3 の補助関数（U7301〜U7336）

> 目的: 手法オーケストレーションの入口（コマンド）と表示の部品を、純粋関数として揃える。外部接続・ファイル書き込み・GUI は含まない。

- 入口の名前と表示: `neo_cmd_dispatch`・`neo_cmd_text`・`neo_cmd_methods`・`neo_cmd_check`・`neo_cmd_plan`・`neo_cmd_eval`。
- 表示の部品: `neo_mem_text`・`neo_tier_text`・`neo_tier_help`・`neo_mode_text`・`neo_gpu_text`・`neo_cpu_text`・`neo_ratio_text`・`neo_minutes_text`・`neo_seconds_text`・`neo_flag_text`・`neo_unit_text`・`neo_resume_text`・`neo_prefetch_text`・`neo_machine_text`・`neo_exit_code`・`neo_config_text`・`neo_eval_order`。
- 値の検査と記録: `neo_checkpoint_name`・`neo_plan_hash`・`neo_run_log`・`neo_window_next`・`neo_step_budget_text`・`neo_offload_check`・`neo_series_check`・`neo_method_reason`・`neo_signature_parse`・`neo_plan_summary`・`neo_error_codes`・`neo_registry_check`。

各関数の仕様と「判断」の行は、それぞれのモジュール冒頭にあります。未確定の判断（例: `neo_seconds_text` の 3600 秒を「1時間0秒」とする）は、要望が出た時点で見直します。

## 9. 段階 3 の補助関数 第三陣（U7701〜U7710、U7811〜U7830）

> 目的: 第二陣の後に残った、利用者が学習と推論の設定で必要とする判定・表示の純粋関数を追加する。画面や学習ループへの配線は別単位で行う。外部接続・ファイル書き込み・実機の読取りは行わない。

- U7701〜U7710: 所要時間・速度比・GPU/CPU 名・RAM の収まり・退避の予算・アイドル率・再試行回数・タイムアウト・拡張子の判定と表示。
- U7811〜U7830: 空き容量・パラメータ数・量子化ビット・サンプル数・バッチ幅・系列長・温度・top-p・top-k・最大トークン・繰り返し罰則・乱数の種・パス安全性・名前の長さ・ラベル・割合・所要時間・日付・時刻・バイト表記・件数表記・列挙・警告・エラー見出し・ヘルプ行・状態バッジ・色・言語・テーマの検査と表示。

各関数は、引数の型が違う時は TypeError、値が範囲外の時は ValueError を返す。bool は数値として扱わない。
