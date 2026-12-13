# 利用者の類型と設定項目

> 目的: このアプリを使う人の類型を洗い出し、それぞれが必要とする設定項目を決める。設定の中身の設計と実装は、この順で後に続く。
> 状態: 設計中
> 最終確認日: 2026-12-11

## 要約

- 利用者は、データセンターや企業に限らない。計算資源（VRAM・RAM・ストレージ・時間）が限られた個人の PC が前提である。
- 利用者は、資源の種類（VRAM・RAM・ストレージのみ）と、やりたいこと（学習・推論・並行作業・レビュー）の組み合わせで決まる。
- 設定は、資源の制約から自動で既定を決め、利用者が上書きできる形にする。
- 作るものは、言語モデルに限らない。キャラクター特化・コード特化・計算特化・LoRA に染まりやすいモデルも、大きいものから小さいものまで扱う。
- 手法は Transformer に限らない。新しい手法を取り入れられる形にする。
- 類型は A〜I の 9 種類に、J〜O の 6 種類（共有機・電池のノート PC・推論のみ・夜は学習昼は推論・不安定な回線・外付けストレージ）を足した 15 種類です（U440）。
- 想定利用者の優先順は、一般の人・企業・逸般人です。既定の画面と値は一般の人に合わせ、企業・逸般人向けは詳細設定に置きます（「優先順位」の節）。
- 資源の設定（U396）は、内製チャットの設定欄（U488）で既定の値を確かめられ、配信の capabilities の `resource_modes`（U490）で画面が読めます。チャットの送信には含めず、起動時の JSON として使います（U488・U490 の節）。画面の既定（`gui/chat/app.js` の `RESOURCE_DEFAULTS`）は `resource_modes.DEFAULTS` と同じ値で、`test_resource_modes_ui_defaults.py` が鍵と値の一致を固定します（U965）。

## 利用者の類型

| 類型 | 資源 | やりたいこと | 主な制約 |
| --- | --- | --- | --- |
| A. VRAM あり・RAM 少なし | VRAM 16〜24 GB、RAM 少 | 中規模の学習・推論 | RAM が足りず、データと重みの読み込みが詰まる |
| B. VRAM なし・RAM 少なし | 内蔵 GPU のみ、RAM 少 | 小さいモデルの学習・推論 | 遅くても止まらないことが重要 |
| C. VRAM・RAM なし・ストレージ有り | ストレージのみ | 遅くても大きいモデルの学習・推論 | 速度は諦め、ディスクを使う（退避・分割） |
| D. 大きいモデルを学習しつつ他の作業 | 中〜大 | 学習と他の作業の両立 | 他の作業が資源を取ると学習を止める |
| E. 小さいモデルを学習しつつ他の作業 | 小 | 学習と他の作業の両立 | 他の作業の邪魔をしない |
| F. 小さいモデルを回しつつ他の作業 | 小 | 推論を常駐させる | 推論の応答を速く保つ |
| G. アプリを実装しながら、余りでローカルのレビュー | 余り | コードレビューを夜間などに回す | 余った資源だけを使う |
| H. 時間をかけて作る人 | 任意 | 数時間〜数日の学習 | 途中の停止と再開 |
| I. 資源が足りないが大きいものを作る人 | 少〜中 | 資源以上の規模を、遅さを許して作る | 退避と分割が前提 |

## 優先順位（一般の人 → 企業 → 逸般人）

要約: 想定する利用者の優先順は、1. 一般の人、2. 企業、3. 逸般人（ハイスペックな個人・研究者）です。既定の画面と既定値は一般の人の環境に合わせ、企業・逸般人向けの設定は詳細設定の中に置きます。企業向けの認証と監査は、一般の人には見えない後付けの機能として扱います。

| 順 | 利用者 | 環境 | 必要な機能 | 既定値への影響 | 対応する類型 |
| --- | --- | --- | --- | --- | --- |
| 1 | 一般の人（最優先） | RAM 8〜16 GB のノート PC。VRAM は無いか少ない | クラウドに送らずに小さな会話・用途特化モデルを作る。一画面で導入と学習が終わる。PC を重くしない既定（CPU を譲る・待機中だけ学習・容量が足りなければ退避）。失敗時の日本語の対処案内 | 既定の値はこの利用者に合わせる（B・C・F の行）。小さい用途プリセットを最初に出す | B・C・F |
| 2 | 企業 | 社内サーバー。学習は社内 GPU サーバー | 社内での配信、利用者の認証（トークン）、誰がいつ何を学習・配信したかの記録（監査）、複数人での共有 | 既定は変えない。認証と監査は詳細設定に置き、一般の人には見せない後付けの機能とする | D・H |
| 3 | 逸般人 | 大きな VRAM・RAM を持つ個人・研究者 | 大きなモデル、新しい手法（MoE・拡散など）、CLI からの細かい制御 | 既定は変えない。上限や手法の選択は詳細設定に置く | A・I |

- 一般の人の既定は、上の「既定の組み合わせ（U412）」の B・C・F の行（スレッド数の割合 0.25〜0.5・nice 5〜10・退避は提案のみ）に合わせます。
- 企業・逸般人の機能が増えても、一般の人の一画面の導入と学習を複雑にしません。

### 現状の分析

実装の有無は、コードと試験で確かめた結果です。

| 利用者 | 項目 | 状態 | 根拠 |
| --- | --- | --- | --- |
| 一般 | 資源の上限と一時停止（CPU を譲る） | 実装済み（`test_resource_modes.py` の `test_limited_switches_nice_and_threads`） | `resource_modes.py` |
| 一般 | GPU が使用中の間だけ一時停止 | 実装済み（`test_resource_wiring.py` の `test_gpu_busy_creates_pause_and_pauses`） | `resources.py` |
| 一般 | 待機中だけ学習（時間帯・操作の検知） | 実装済み（`test_idle_window.py` の `test_decide_outside_window_and_active`） | `idle_window.py` |
| 一般 | 常駐の監視 | 部分実装（`test_idle_daemon.py` の `test_default_is_stopped`。既定は停止で、画面から始める手段が無い） | `idle_daemon.py` |
| 一般 | 容量が足りない時の退避 | 部分実装（`test_spill.py` の `test_spill_check_need_vs_limit`。`train` への接続は U503 で残り） | `spill.py` |
| 一般 | 機器から類型を選び既定を決める | 実装済み（op `profile_defaults`。`op_entry_reject_test.go` で入口を確認） | `user_profile.py` |
| 一般 | 小さいモデルの用途プリセット | 実装済み（`test_presets.py` の `test_every_preset_and_rule_passes_the_trainer_check`、`preset_test.go` の `TestPresetListOverGo`） | `presets.py` |
| 一般 | 一画面の導入と学習 | 部分実装（学習画面 `gui/learn` は学習の入力欄のみ。環境導入は `tools/setup_train_env.sh` の手動実行） | `gui/learn/index.html` |
| 一般 | 失敗時の日本語の対処案内 | 部分実装（`error_table_test.go` の `TestStderrToCodeTable` で符号は決まる。画面は入力の誤りだけを日本語で返し、メモリ不足・容量不足への対処は出さない） | `main.go`・`gui/learn/app.js` |
| 企業 | 配信の認証（トークン） | 実装済み（`test_serve_remote_auth.py` の `test_wrong_or_missing_token_is_401`） | `serve_main.py` の `OLL_SERVE_TOKEN` |
| 企業 | 利用者ごとの認証・複数人の共有 | 実装済み（`tokens.py` の名前付き複数トークンに加え、ハッシュだけをファイルに持つ `user_tokens.py`。環境変数 `OLL_SERVE_TOKEN_STORE`。`test_user_tokens.py`。単一トークンの `OLL_SERVE_TOKEN` も従来どおり動く） | `serve_main.py`・`user_tokens.py` |
| 企業 | 監査の記録 | 実装済み（`audit_log.py` の追記のみの `audit.jsonl`。各行に直前の行のハッシュ `prev` を持ち、`verify_chain` で改ざんを検出。配信の要求と、学習系 op（train・regrowth・finetune・distill）の入口 `trainer.py` で記録。`test_audit_chain.py`。学習の記録は環境変数 `OLL_SERVE_AUDIT_LOG` の指定時のみ） | `audit_log.py` |
| 逸般人 | 大きなモデル（llama・hybrid） | 実装済み（`llama_test.go` の `TestLlamaTrainsAndGenerates`、`hybrid_roundtrip_test.go` の `TestHybridRoundTripOverGo`） | `trainer.py` の `ARCHES` |
| 逸般人 | CLI からの細かい制御 | 実装済み（`main.go` の op 一覧に約 150 の op。入口の検査は `op_entry_reject_test.go`） | `core/cmd/mods/train/main.go` |
| 逸般人 | MoE | 未実装（設計は `llm-training.md` の「9. MoE」だけで、コードは無い） | `llm-training.md` |
| 逸般人 | 拡散 | 未実装・設計書なし（`txt2img` は画素の自己回帰で、拡散ではない） | `txt2img.py` |

未実装・部分実装のうち、設計書に根拠があるものを作業表に登録します。順番は、一般の人 → 企業 → 逸般人の順です。拡散は設計書に根拠が無いため、登録しません。

### 企業向けの認証と監査（U543・U544・U559・U560）

要約: 配信のトークンを利用者ごとに分けて名前付きで複数持てるようにし（U543）、誰がいつ何を学習・配信したかを追記のみの JSONL に残します（U544）。トークンの表は `OLL_SERVE_TOKENS_FILE` のファイルから SIGHUP で読み直せ、失敗時は古い表のまま監査に残します（U569）。監査は利用者・操作・結果・期間で検索でき（U559）、トークンには有効期限を付けられます（U560）。どれも環境変数で有効にする後付けの機能で、設定が無ければ従来と同じ動きです。

| 項目 | 内容 | 試験 |
| --- | --- | --- |
| 利用者ごとのトークン（U543） | `OLL_SERVE_TOKENS` に `名前=トークン` を改行か `,` で並べます。従来の `OLL_SERVE_TOKEN` は利用者名 `default` として併用できます。トークンは 16 文字以上、名前は英数字・`_`・`.`・`-` の 1〜32 文字で、名前・トークンの重複は起動時に拒否します。値は保存・ログ出力せず、記録に残すのは名前だけです。不正・無しは 401 です（`tokens.py`、`serve_main.with_auth`） | `test_tokens.py` の `test_parse_newline_and_comma`・`test_short_token_and_bad_name_rejected_without_value`・`test_duplicates_rejected`・`test_load_from_env_merges_single_as_default`・`test_identify`、`test_audit_log.py` の `test_per_user_tokens_and_audit_rows` |
| 監査の記録（U544） | `OLL_SERVE_AUDIT_LOG` に指定したファイルへ、1 行 1 件の JSON（`time`（UTC）・`user`・`op`・`result`）を追記だけします。`op` は `/ops/<名前>` や `/package` のような経路名で、絶対パス・トークン・本文は書きません。実行前に `開始` を書き、書けなければ 503 で実行しません。実行後に `成功`（400 未満）か `失敗` を書きます（`audit_log.py`） | `test_audit_log.py` の `test_append_only_and_shape`・`test_bad_fields_rejected`・`test_unwritable_raises`・`test_audit_op_name_narrows_input`・`test_unwritable_audit_blocks_the_operation`・`test_without_audit_behaves_as_before` |
| トークン表の読み直し（U569） | `OLL_SERVE_TOKENS_FILE` に `名前=トークン` の表を書いたファイルを指定すると、起動時に読み、`SIGHUP` で読み直します。環境変数は起動後に変わらないため、読み直すのはファイルの中身だけです。読み直しが成功すると、完成した新しい表を一度に入れ替えます。失敗（形の誤り・重複・空・読めない）した時は古い表のまま配信を続け、標準エラーに理由を書き、監査に `利用者 -`・`操作 /tokens/reload`・`結果 失敗` を残します。成功も `成功` として残します（トークンの値は書きません）。認証が無い起動や、ファイル指定の無い起動では読み直しは登録しません（`tokens.load_from_env`、`serve_main._reload_tokens`、`_install_reload_signal`） | `test_tokens.py` の `test_token_file_is_read_with_env_tokens`・`test_missing_token_file_rejected_without_value`・`test_bad_token_file_content_rejected_without_value`、`test_serve_main.py` の `ServeTokenReloadTest`（読み直しの成功で入れ替わる・形の誤りや空で古い表が残り監査に `失敗` が残る・失敗の後の成功・SIGHUP で読み直しが呼ばれる・監査なし） |
| 監査の読み出しと検索（U559） | `audit_log.read_records` が記録を先頭から読み、壊れた行（JSON でない・項目の過不足・時刻や結果の不正・途中で切れた行）は読み飛ばします。`search_records`（`AuditLog.search`）は `user`・`op`（完全一致）・`result`・`since`・`until`（`YYYY-MM-DDTHH:MM:SSZ`、両端を含む）を AND で絞り、新しい側から `limit` 件（1〜1000、既定 100）を記録順で返します。条件の形が不正（`since` が `until` より後を含む）なら `AuditError` です。配信では認証後に `POST /audit/search`（本文は上の条件だけの JSON。未知の項目・不正な条件は 400）で使え、監査を有効にした時だけ働きます。この読み出し自体は記録しません。利用者の role（U832。`user_tokens` の保存形式に `role`（`admin` か `user`）を持ち、既定は `user`）で、admin は全件、user は自分の利用者名の記録だけを読めます。user が他人の名前を指定すると 403 です（`serve_main.scope_search`。role の無い既存のトークンと表のトークンは user）。 | `test_audit_log.py` の `AuditSearchTest`、`ExpiryAndSearchServeTest.test_search_requires_auth_and_filters` |
| トークンの有効期限と失効（U560） | `OLL_SERVE_TOKENS`（とファイル）の項を `名前=トークン@exp:2030-12-31T23:59:59Z` と書くと、その時刻（UTC・秒まで、暦として正しいもの）以降は期限切れです（ちょうどの時刻も期限切れ）。期限の形が不正なら起動・読み直しを拒否します（理由にトークン・期限の値は書きません）。`@exp:` が無い項と `OLL_SERVE_TOKEN`（default）は無期限です。期限切れのトークンは 401 を返し、監査に `利用者 名前`・`結果 期限切れ` を 1 行残します（開始・成功・失敗は残しません）。期限は表と一緒に SIGHUP で読み直せます。失効は、表から名前を消して SIGHUP で読み直すことで行い、以後は 401（記録しない通常の不一致）になります（`tokens.parse_tokens_ex`・`is_expired`、`serve_main.with_auth`） | `test_tokens.py` の `TokenExpiryTest`、`test_audit_log.py` の `ExpiryAndSearchServeTest.test_expired_token_is_401_and_audited` |

- 監査を使うには利用者を特定するため、トークンの設定が必要です。
- 読み直しの失敗は、トークンの値を含まない理由だけを標準エラーと監査に残します。認証を外す（空の表）読み直しは拒否します。
- 実行後の `成功`・`失敗` の追記に失敗した時は、実行済みの操作を戻せないため標準エラーへ書くだけです。先に `開始` が残ります。
- `成功`・`失敗` の行は応答のヘッダを送る前に書くため、応答を受け取った時点で行が存在します。
- stream の操作は応答の先頭で 200 を返すため、始めた後の失敗は `成功` と記録されます。
- 401 になった要求は、期限切れ（利用者が分かる）を除いて記録しません（利用者が特定できず、記録の肥大化を避けるため）。

#### 実装状況（U567）

- `serve_main.py` の `main()` は、引数に `--audit-query` か `--check-tokens` があると配信を起動せず `cli_admin.run` に渡します（`--kind` などは不要）。
- `--audit-query`: `--audit-file`（省略時は `OLL_SERVE_AUDIT_LOG`）を `audit_log.search_records` で検索し、`--user`・`--op`・`--result`・`--since`・`--until`・`--limit` で絞って `time`・`user`・`op`・`result` だけを 1 行 1 件の JSON で出します。
- `--check-tokens`: `--tokens-file`（省略時は `OLL_SERVE_TOKENS_FILE`）を `tokens.load_with_expiry` で読み、名前順に `name`・`expiry`・`status`（有効 / 期限切れ）だけを出します。トークンの値は出しません。
- 期間の形が不正、件数が 0 以下か 1000 超、表や監査のファイルが無い・不正、両方同時の指定は、標準エラーに日本語で理由を書いて終了コード 2 です。
- 試験は `test_cli_admin.py`（絞り込み・件数・値が出ないこと・期限切れ・不正引数の拒否）と `test_serve_main.py` の `ServeMainAdminDispatchTest` です。

## 設定項目（類型ごとに必要なもの）

| 設定 | 目的 | 対象の類型 | 既定 |
| --- | --- | --- | --- |
| 機器の判定 | RAM・VRAM・ストレージを読み、入る規模だけを既定にする | 全部 | 自動（U398） |
| 資源の上限 | CPU スレッド数・RAM の上限 | D・E・F・G | 作業の邪魔にならない値 |
| 優先度 | 学習・推論の nice を上げる（他の作業を優先） | D・E・F・G | 低め |
| 占有モード | 応答時だけ使い切る／常に控えめに使う | F | 控えめ |
| 退避先 | VRAM・RAM が足りない時にストレージへ退避する場所とサイズ | C・I・D | 無効（有効化は利用者が選ぶ） |
| 停止と再開 | 一時停止の印、チェックポイントからの再開 | H・D・E | 有効 |
| 時間の見積もり | 数ステップの計測から残り時間を出す | H・I | 有効 |
| 規模の選択 | 小・中・大のプリセット、または直接の値 | 全部 | 機器の判定から |
| 夜間・アイドル時のみ | 利用者が操作していない時だけ走らせる | G・H | 無効 |
| 余った資源の使用 | 他の作業が使っていない分だけ使う | G | 無効 |

## 既定の組み合わせ（U412）

要約: 機器の判定（U398）の結果から類型を選び、類型ごとに資源の設定（U400）と規模の上限の既定を決めます。既定はすべて利用者が上書きでき、危ない上書きには警告を出します。この節の値は設計上の初期値で、実測で確かめたものではありません。実測が要るものは「未確定」と書きます。

### 1. 機器の判定から類型を選ぶ規則

類型は 2 段で決めます。まず資源（VRAM・RAM・ストレージ）から A・B・C・I のどれに近いかを決め、次に利用者の意図（学習と他の作業の両立、常駐、夜間、長時間）で D〜H を重ねます。意図は機器からは分からないので、利用者が選びます。選ばない時は資源の類型だけを使います。

資源の量は、`detect()` の `vram_bytes`（空き）と `ram_bytes`（MemAvailable）を GB に直して比べます。ストレージの空きは `detect()` がまだ読まないため、追加が要ります。区切りの値は設計で確定しています。根拠は、一般の人の機器（12 GB 級の GPU、8 GB 級のノート PC）と、類型の表（A は VRAM 16〜24 GB）です。実機での検証は別の作業単位で行います。

| 順 | 条件（VRAM の空き・RAM の空き・ストレージの空き） | 資源の類型 | 根拠 |
| --- | --- | --- | --- |
| 1 | VRAM が 12 GB 以上 | A | 類型の表の 16〜24 GB に近い下限。12 GB 級の GPU を持つ一般の機器を A に含めるため（確定） |
| 2 | VRAM が 12 GB 未満で、RAM が 8 GB 以上 | 小さい GPU か CPU のみ。B の拡張として扱い、規模の上限だけ RAM から決める | 最も入る規模が RAM で決まるため |
| 3 | VRAM が 0 で、RAM が 8 GB 未満 | B | 類型の表の「内蔵 GPU のみ・RAM 少」 |
| 4 | RAM が 4 GB 未満で、ストレージの空きが 50 GB 以上 | C | 退避先に使える量。空きが 50 GB あれば退避先として十分とみなす（確定） |
| 5 | 利用者が、機器の判定で入らない規模を指定 | I | 資源以上の規模を、遅さを許して作る類型 |

「RAM が少ない」の境界（8 GB・4 GB）は、`size-large`（約 2500 万パラメータ）の概算が約 644 MiB（バッチ 16）であることから、数 GB で小〜中規模が入ることに加え、8 GB 級のノート PC が一般的であることを根拠に確定した区切りです。実機での検証は別の作業単位で行います。

意図による重ね方は次のとおりです。

| 意図 | 重ねる類型 | 変えるもの |
| --- | --- | --- |
| 学習しつつ他の作業（大きい） | D | 資源の上限を絞り、優先度を下げる |
| 学習しつつ他の作業（小さい） | E | 同上。さらに絞る |
| 小さいモデルの推論を常駐 | F | 応答を速く保つため、nice は控えめ |
| 余りでレビュー | G | 最も絞り、優先度を最低にする |
| 数時間〜数日 | H | 一時停止と再開を必ず有効にする |

### 2. 類型ごとの既定の値

割合は、実際の値へ次のように直します。スレッド数の上限は `threads = max(1, floor(cores × 割合))`（コア数が取れない時は 0 で変えません）、RAM の上限は `ram_limit_mb = floor(ram_bytes × 割合 / 2^20)`（RAM が取れない時は 0）です。

| 類型 | スレッド数の割合 | nice | RAM の上限の割合 | pause | 退避 | 規模の上限 | なぜその値か |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 0.75 | 0 | 0.7 | 有効 | 無効 | VRAM の 80% に入る規模 | 重い処理は GPU が受け持つため、CPU は 4 分の 3 まで使って読み込みの詰まりを避ける |
| B | 0.5 | 5 | 0.6 | 有効 | 無効 | RAM の 80% に入る規模（小さいプリセット） | 遅くても止まらないことが目的なので、余裕を残す |
| C | 0.5 | 10 | 0.5 | 有効 | 無効（入らない時に有効化を提案） | ストレージ次第。未確定 | 速度は諦める類型なので、他の作業を優先する |
| D | 0.5 | 10 | 0.5 | 有効 | 無効 | RAM または VRAM の 80%（絞った上限の中） | 他の作業が資源を取ると止める必要があるため、半分で止める |
| E | 0.25 | 10 | 0.4 | 有効 | 無効 | 小さいプリセットまで | 他の作業の邪魔をしないことを優先する |
| F | 0.25 | 5 | 0.3 | 無効 | 無効 | 小さいプリセットまで | 応答を速く保つため nice は上げすぎない。常駐なので停止の印は使わない |
| G | 0.25 | 19 | 0.3 | 有効 | 無効 | 小さいプリセットまで | 余った分だけ使うので、優先度を最低にする |
| H | 0.75 | 0 | 0.7 | 有効（必須） | 無効 | 機器の 80% に入る規模 | 長時間の学習は止まっても続きから再開できることが要るため |
| I | 0.75 | 5 | 0.7 | 有効 | 無効（入らない判定の時に有効化を提案） | 機器の判定を超える規模を許す（`skip_hardware_check` は利用者が明示） | 退避と分割が前提のため、速度より完走を優先する |

- 規模の上限は、既存の `check_fits`（`margin` の既定は 0.8）をそのまま使います。上限の規模の目安は、概算の必要量が `size-small` 約 10 MiB、`chat-tiny` 約 15 MiB、`code-tiny` 約 34 MiB、`size-large` 約 644 MiB です。いずれも `estimate_train_bytes` の概算で、実測ではありません。
- 退避は、全類型で既定を無効にします。上の「設定項目」の表（退避先の既定は無効）に合わせるためです。C と I は、判定で入らないと出た時に、有効化を提案します。自動では有効にしません。
- 割合の値（0.25〜0.75）と nice の値は、この設計で置いた初期値です。根拠は上の「なぜその値か」で、実測による確かめは未確定です。

### 3. 利用者が上書きできる範囲と警告

| 項目 | 上書きできる範囲 | 警告を出す場合 |
| --- | --- | --- |
| スレッド数 | 1 からコア数まで。0 は変えない | コア数を超える、またはコア数と同じ（他の作業が遅くなる） |
| nice | 0 から 19（`os.nice` で増やす量） | 0 に下げる（D・E・F・G の類型では他の作業を妨げる） |
| RAM の上限 | 0（無制限）または MiB の値 | 0 にする、または利用可能 RAM の 90% を超える |
| pause | 有効・無効 | H・D で無効にする（止めて再開できない） |
| 退避 | 有効・無効 | 有効にした時の遅さ（実測は未確定） |
| 規模 | プリセットまたは直接の値 | 機器の判定で入らない時は、既存どおり拒否。`skip_hardware_check` を明示した時だけ通す |

警告は学習を止めません。表示するだけで、結果の `limits.warnings` と同じ場所に残します。入らない規模の拒否だけが、既存の動作（InputError）のままです。

### 4. 既定が対応する既存の設定名

| 既定の値 | 作業単位 | 既存の名前 |
| --- | --- | --- |
| 機器の判定 | U398 | `hardware.detect()`・`check_fits(cfg, hw, margin)`・`alternatives()`・op `hardware_check` |
| 規模の上限 | U398 | `check_fits` の `margin`（0.8）と `skip_hardware_check` |
| スレッド数の割合 | U400 | `threads`（`apply_limits` が `torch.set_num_threads` へ渡す） |
| nice | U400 | `nice`（`apply_limits` が `os.nice` へ渡す） |
| RAM の上限 | U400 | `ram_limit_mb`（`check_ram_limit`） |
| pause | U400 | `pause_file`（`pause_requested`）と `resume` |
| 時間の見積もり | U399 | op `time_estimate`（H・I は既定で有効） |
| 資源の表示 | U401 | `GET /resources`（`ram_free_bytes`・`vram_free_bytes`・`cores`・`alternatives`） |

### 5. 未確定のこと

- 実装済み（U422）: `core/cmd/mods/train/user_profile.py` と op `profile_defaults`（試験は `test_profile.py`）。入力は `intent`（必須。`none` か D〜H）・`oversize`・`overrides`（`threads`・`nice`・`ram_limit_mb`・`pause`）・`storage_path`。結果は `type`・`resource_type`・`reason`・`defaults`・`effective`・`warnings`・`hardware` です。
- 実装で決めたこと: 規則 2（VRAM が 12 GB 未満で RAM が 8 GB 以上）と規則 3 は、どちらも類型 B として扱います。判定の分岐は `RAM_LOW_GB`（8 GB）で分け、理由の文（`reason`）で規則 2 と規則 3 を区別します（類型と資源の類型は変えません。U960）。RAM が読めない時も B（安全側）です。規則 4（C）は VRAM が無い時だけです。C と I には意図（D〜H）を重ねません。範囲外の型・値と未知のキーは拒否し、範囲内の危ない値は `warnings` に残します。pause は真偽値で返し、`pause_file` のパスは割り当てません。
- 実装の注意: モジュール名を `profile.py` にすると標準ライブラリの `profile` を隠し、torch の import（`cProfile`）が壊れるため、`user_profile.py` にしました。
- ストレージの空きは、`detect()` を変えず、op が `storage_path` から `shutil.disk_usage` で読みます。実装済み（U505）: `read_free_bytes`（`user_profile.py`）が読み、読めない時は None です。None の時、または空きが 50 GB 未満の時は、退避先の既定の提案（`spill_default`）を出しません。提案は自動では有効にせず、上限の目安は空きの 50% です（初期値・未確定）。結果に `spill`（`suggest`・`limit_bytes`・`reason`）を足しました。`detect()` への追加は未実装です。試験は `test_storage_free.py` です。
- 退避の設定名は `spill_dir`・`spill_limit_bytes` に決まりました（U420）。有効にした時の遅さの実測は未確定です。
- VRAM 12 GB・RAM 8 GB と 4 GB・ストレージ 50 GB の区切りは設計で確定しています（根拠は 12 GB 級の GPU・8 GB 級のノート PC など一般の機器）。実機での検証は別の作業単位で行います。
- スレッド数と RAM の割合、nice の値が、他の作業の体感を実際に守るかは未確定です。
- 実装済み（U557）: 停止の印（`pause_file`）の既定の置き場所は `resources.default_pause_file()` です。`XDG_STATE_HOME`（無ければ `~/.local/state`）の下の `open-llm-learner/pause.flag` を返すだけで、印は作りません。`profile_defaults` は pause が有効な類型だけ、その既定を結果の `pause_file` に割り当てます（無効な類型は空文字）。`trainer.py` の `DEFAULTS` の `pause_file`（空文字）は変えていません。学習の既定を変えるには、`trainer.py` の 1 行の変更が別途要ります（未確定）。試験は `test_storage_free.py` の `test_default_pause_file_not_empty` と `test_profile_assigns_pause_file` です。
- 実装状況（U583・U582・U585 のうち U583）: `trainer.DEFAULTS` の `pause_file` の既定を `resources.default_pause_file()` に揃えました。要求に `pause_file` が無い学習は、この場所の印を毎反復で確かめます（印は作らないので、印が無ければ従来と同じ動きです）。空文字を明示すれば従来どおり印を使いません。試験は `test_thick_validation.py` の `test_default_pause_file_matches_resources`。なお `config.json` の `pause_file` には、この既定のパスが入ります。
- 夜間・アイドル時のみと、余った資源の使用（G）は、「夜間・アイドル時と余った資源（U411）」の節で設計しました。

## 退避先（U410）

要約: 学習で VRAM・RAM に入らないものを、利用者が指定したフォルダへ一時的に退避する設計です。既定は無効で、有効にするのは利用者です。退避は遅いので、その旨を明示し、時間の見積もり（U399）に退避の分を加えます。この節は設計だけで、実装と実測はまだありません。実測が要るものは「未確定」と書きます。

### 1. 退避の対象と順

`estimate_train_bytes` の内訳（重み 4 バイト・Adam の状態 8 バイト・勾配 4 バイトが 1 パラメータあたり。活性化は別）に基づいて、次の順で退避します。前の項目で `check_fits` が通れば、後の項目は退避しません。

| 順 | 対象 | 退避する理由 | 読み戻し |
| --- | --- | --- | --- |
| 1 | 最適化の状態（Adam の 2 つの値） | 重みの 2 倍で最大です。更新の瞬間にしか使いません | 更新のたびに、層（パラメータの束）ごとに読み戻します |
| 2 | データの一部（未使用のバッチの元） | 学習の計算に要らない間は、ファイルから読めば足ります | 次のバッチに要る分だけ読みます |
| 3 | 重み・勾配 | 前向きと後ろ向きで層ごとに順に使うため、使わない層を退避できます | 使う層の直前に読みます |
| 4 | 活性化 | 退避せず、再計算（勾配チェックポイント）を先に使います。保存して読み戻すより、計算のほうが速い場合が多いと考えます（推測。実測は未確定） | 該当なし |

- 順の根拠は、大きさ（最適化の状態が最大）と、使う頻度（更新の時だけ）です。実機での順の妥当性は未確定です。
- 学習の途中の重みが読み戻せない状態を作らないため、重みの退避（3）は、最適化の状態とデータの退避（1・2）でも入らない時に限ります。

### 2. 退避先の場所と上限

- 退避先: 利用者が指定するフォルダです。指定が無い時は、退避を使いません。
- 容量の上限: 退避に使う最大バイト数を利用者が指定します。既定は無効（0）です。
- 止める条件: 退避を始める前に、必要量の見積もりが上限を超える時、または退避先の空きが上限を下回る時は、学習を始めずに拒否します。実行中に空きが上限を下回った時は、チェックポイントを保存して止めます。
- 設定名は未確定です。`user-profiles.md` の「設定項目」表の「退避先」（場所とサイズ）に対応する 2 つ（場所・上限）を置く予定です。
- ストレージの空きは、`profile_defaults` の `storage_path` から読みます（U505）。`detect(storage_path)` にも空き（`storage_free_bytes`）を足しました（U556）。場所が無い・読めない時は None で、未測定として扱います。試験は `test_storage_free.py` の `test_detect_storage_free` です。`spill.py` の `spill_check` は、従来どおり退避先の空きを `open_spill` で確かめます。

### 3. 退避の方式

- 書き込みは、同じフォルダの一時ファイルへ書いてから置き換えます（U373 の `atomic_io`）。途中で落ちても、読み戻せる古い退避が残ります。
- 読み戻しは、必要な分（層・バッチ単位）だけです。全体を一度に RAM へ戻しません。
- 退避の残骸はチェックポイントと成果物に含めません。チェックポイントは、退避した状態を読み戻した上で、現在の形式（`model.pt` など）で保存します。退避フォルダのファイルを、成果物の一覧・梱包・読み込みの対象にしません。
- 退避の途中状態から学習を再開できるかは未確定です。当面は、チェックポイントからの再開だけを前提にします。

### 4. 速度の扱い

- 有効にする時と学習の開始前に、「退避を使うと大幅に遅くなる」ことを利用者へ示します。遅さの倍率は実測が無いため、数値は出しません（未確定）。
- 見積もり（U399）への加え方: 1 ステップあたりの退避の量（バイト）を、退避先の読み書き速度で割った時間を、`measure_step_seconds` の結果に足します。読み書き速度は、退避先で小さなファイルを書き読みして測ります（方式は未確定）。注記には「退避を含む概算」と明記します。
- `time_estimate` は成果物を書かない約束があるため、速度の測定の一時ファイルは、測定の後に消します。

### 5. 安全

- 退避は、指定フォルダの下に専用のサブフォルダ（学習ごとに別の名前）を作って、その中だけに書きます。指定フォルダのほかのファイルは読みも消しもしません。
- 消すのは、自分が作った専用サブフォルダだけです。学習の終了時と、停止（pause ではなく中止）の時に消します。異常終了で残った場合は、次回の起動時に、専用サブフォルダの目印がある古いものだけを消す案ですが、その扱いは未確定です。
- 退避先が、成果物のフォルダ（`out_dir`）か `docs/design` の内側（同じフォルダを含む）なら、`open_spill` が `SpillError` で拒否します。比べ方は絶対パスの文字列比較で、シンボリックリンクは解きません（試験は `test_spill_folder_check.py`）。
- 退避の内容は学習の中間状態であり、秘密の情報を含む場合があります。他の利用者が読めない権限で作ります（推測。OS ごとの扱いは未確定）。

### 6. 未確定のこと

- 実装済み（U420 の最小版）: `core/cmd/mods/train/spill.py` と op `spill_check`（試験は `test_spill.py`）。設定名は `spill_dir`（既定 空）と `spill_limit_bytes`（既定 0）で、どちらかが空・0 なら無効です。
- 実装で決めたこと: 専用サブフォルダ `spill-<id>` と目印ファイルを作り、書き込みは `atomic_write` です。ファイル名は英数字・`_`・`.`・`-` だけで、先頭のドットと区切りは拒否します。合計が上限を超える `put` は、書かずに `SpillError` で失敗します。掃除は目印のあるサブフォルダの、自分が書いたファイルだけを消し、見知らぬファイルが残れば消しません。退避先が無い・書けない・上限 0 の時は、退避を無効にして警告を返します。上限が空きを超える時は拒否します。`spill_check` は `check_fits` と同じ式で、入らない分の概算（`need_bytes`）を上限と比べます。
- 試験との対応: 既定の無効・警告・上限・掃除・原子的な置き換え・op の拒否は `test_spill.py` で確かめています。
- 実装済み: `train` への接続（退避の実際の使用）、退避の順の適用（最適化の状態・重み・勾配。`apply_order` と U602・U722 の接続）、退避からの再開（U723）、異常終了後の掃除（`spill.cleanup_stale`）。試験は `test_recycle_weights.py`・`test_recycle_weights_resume.py`・`test_recycle_weights_reject.py` です。実機（GPU・実際の VRAM と RAM）での効果は未確認です。
- 実装済み（U841）: データの退避（順の 2 番目）は `core/cmd/mods/train/data_offload.py` で、`trainer.py` の反復が、退避した学習データを必要な区間だけ読み戻します。既定は退避しない（`spill_data: true` の時だけ使う）です。試験は `test_data_offload.py` です。
- 未確定: 遅さの倍率、読み書き速度の測り方、成果物フォルダの内側でないことの確認。

## 夜間・アイドル時と余った資源（U411）

要約: 利用者が PC を使っていない時間だけ、学習を走らせる設計です。使っている兆しを検知したら、既存の一時停止（U400 の `pause_file`）で止め、チェックポイントから再開します。夜間の時間帯は設定で決め、既定は無効です。走らせる量は、他のプロセスの CPU・RAM の空きから上限を決め、U400 の `threads` と `ram_limit_mb` に渡します。実装は、時間帯の判定と最終入力の読取りに加え、画面ロックと CPU 負荷の読取りを引数で差し替えられる最小版です（U477）。既定の読取りは従来どおり（最終入力は xprintidle）で、読取りが取れない時は安全側（止める）に倒します。要求の `os_readers` が真の時は、画面ロックと CPU に Linux の実読取り（U506）を使います。走らせる量の計算（`resources.compute_spare`・`apply_spare_to_cfg`、U514）は純関数として実装済みで、呼んだ時だけ効きます（既定は変えません）。最終入力の OS 別の読取り（U512）、曜日ごとの時間帯と再開待ち（U513）、常駐の監視（U515・既定は停止）は実装済みです。実測が要るものは「未確定」と書きます。対象の類型は G（余りでレビュー）と H（長時間の学習）です。

### 1. 操作の検知

利用者が PC を使っているかを、次の信号の組み合わせで判定します。どれか 1 つでも「使っている」なら、使っているものとして扱います（安全側）。

| 信号 | 内容 | 取れる範囲 |
| --- | --- | --- |
| 入力の最終時刻 | キーボード・マウスの最後の操作からの経過秒 | Windows は `GetLastInputInfo`、macOS は IOKit の `HIDIdleTime`、Linux は X11 の XScreenSaver 拡張で取れます。Wayland と、画面の無いサーバーでは標準では取れません（推測。環境ごとの確認は未確定） |
| 画面のロック | ロック中は操作していないとみなす | OS ごとに取り方が違い、取れない環境があります。取れない時は使いません |
| CPU の使用率 | 学習以外のプロセスの CPU 使用率 | 全 OS で取れる見込みです（`psutil` を使えるかは未確定。標準ライブラリだけでの代替は未確定） |

- 取れない時の既定: 入力の最終時刻が取れない環境では、検知を「取れない」と記録し、安全側として、時間帯の内側でも自動では走らせません。利用者が明示して「検知なしで時間帯だけで走らせる」を選んだ時に限り、走らせます。
- 「使っていない」と判定する条件は、入力の最終時刻が閾値以上、かつ CPU 使用率が閾値未満です。閾値の値（入力の無音の秒数、CPU の割合、判定の平滑化の長さ）は未確定です。初期値の案は、実測を取ってから決めます。
- 画面のロックは、ロック中なら入力の閾値を待たずに「使っていない」とする補助にとどめます。ロックの検知が OS で揃わないため、必須にはしません（推測。根拠: 取得方法が OS 依存）。

### 2. 時間帯の指定

- 夜間の開始時刻と終了時刻を、曜日ごとに設定で決めます（例: 月〜金は 23:00 から翌 6:00）。終了が開始より前の時は、日をまたぐ時間帯として扱います。
- 時刻は PC のローカル時刻です。夏時間などで 1 時間ずれる日の扱いは未確定です。
- 既定は無効です。有効にした時だけ、時間帯の内側で、かつ「使っていない」と判定された間だけ走らせます。時間帯を指定しない場合は、アイドル検知だけで判断する選択肢を用意します（既定は無効のまま）。
- 設定名は未確定です。`user-profiles.md` の「設定項目」表の「夜間・アイドル時のみ」（G・H）に対応します。

### 3. 動作（止める・再開する）

- 検知は学習とは別の監視（別スレッドまたは別プロセス）が行い、「使っている」と判定したら、U400 の `pause_file` に指す印のファイルを作ります。学習は各ステップの後に `pause_requested` で印を確かめ、チェックポイント（`checkpoint.pt`）を保存して止まります。
- 時間帯が終わった時も、同じ方法で止めます。
- 再開は、監視が「使っていない」状態を一定の時間続けて確認し、時間帯の内側であれば、印を消して `resume: true` で同じ設定を起動します。再開までの待ち時間（頻繁な停止と再開を避けるため）は未確定です。
- 止めるまでの遅れの上限: 既存の仕組みは各ステップの後にだけ印を確かめるため、遅れは「検知の周期 + 1 ステップの所要時間 + チェックポイントの保存時間」になります。1 ステップが長い設定では、利用者へ影響が出ます。上限の目標は、検知の周期を 5 秒、全体の遅れを 30 秒以内とする案です（初期の目標で、実測の根拠はありません。未確定）。1 ステップが目標を超える設定では、警告を出して、時間帯・アイドルの機能の有効化を拒否するか、ステップの内側で印を確かめる変更が要るかは未確定です。
- 最終ステップでは止めず完走する既存の約束（U400）は変えません。
- 強制終了はしません。止める手段は、既存の一時停止だけです。

### 4. 余った資源

- 他のプロセスの CPU・RAM の使用を、一定の周期で読みます。学習自身の分は除きます（除き方は未確定）。
- CPU: `空きコア数 = コア数 - 他のプロセスが使っているコア数相当` を求め、余裕の割合（例: 0.8）を掛けて切り捨てた値を `threads` の上限にします。最小は 1 です。
- RAM: `空き RAM`（他のプロセスが使っていない分）から余裕を引いた値を、MiB にして `ram_limit_mb` にします。余裕の割合は、U412 の「割合の値」と同じ考え方で、初期値は未確定です。
- 上限の渡し方: `apply_limits` は開始時に 1 回だけ `threads` を適用し、`ram_limit_mb` は開始前の見積もり（`check_ram_limit`）だけで使います。そのため、走行中に上限を変える仕組みは今ありません。当面は、再開のたびに最新の空きから `threads` と `ram_limit_mb` を決め直して渡します。走行中の動的な変更は未確定で、後の設計に残します。
- 余った分が `check_fits` を通らない規模の時は、U398 の既存の動作（開始の拒否と代替の提示）に従います。
- 使う量が下限（`threads` = 1 かつ RAM が最小の見積もり）に届かない時は、走らせずに待機とし、理由を記録します。

### 4b. 余力を残す実行の判定（U572）

- `headroom.decide_headroom` は、空きコア・空き RAM の率と時間帯（`idle_window` の窓・曜日の枠）から、スレッド数・並列数・一時停止の可否を決める純粋関数です。時刻（0 時からの分）と余力は引数で渡します。
- 窓の外は `stop`（threads 0・parallel 0・pause 真。資源を返す）。空きコア率または空き RAM 率が 5% 未満なら `pause`（初期値で実測の根拠は無い。未確定）。余力が少なければ `throttle` で、スレッドは上限 × 空きコア率を切り捨てて最低 1、並列数は空きコア ÷ スレッド数（最低 1、`max_parallel` 以下）。余力が十分でも `busy_threads`（0 ならコア数）を超えません。
- `resources.apply_headroom_to_cfg` が判定を学習設定へ重ねます（threads は利用者の上限を超えず、`headroom_action`・`headroom_reason`・`headroom_parallel` を付ける）。
- 学習への接続（U661）: 要求に `headroom_enabled: true` を入れた時だけ、`trainer._train_body` が余力判定（`trainer.read_headroom_decision`。時刻・空きコア・空き RAM を読んで `decide_headroom` を呼ぶ）を使います。既定は無効で、従来と同じ動きです。
  - 開始時に 1 回判定し、`apply_headroom_to_cfg` の結果の threads を `apply_limits` に渡します（二重適用はしません。走行中は同じ関数の結果で上書きするだけです）。
  - 走行中は `headroom_every` ステップごと（既定 50）に判定します。`stop`・`pause` なら `headroom` の通知を出し、停止の印（`stop_key` と `request_stop` が使う `stop_event`）を立てて、既存の停止の経路で直近のチェックポイントを保存して `stopped: true` で戻ります。`throttle` は threads だけを `torch.set_num_threads` で更新します（優先度は触りません）。
  - 窓の設定（`idle_*`）・`busy_threads`・`max_parallel` は要求から読みます。
  - 接続済み（U931）: `parallel`（並列数）は、指定された時だけ `resources.clamp_parallel` で 1 以上・論理コア数以下・資源方式の上限（`threads`・`idle_threads`・`busy_threads` の小さい方）以下に丸め、`torch.set_num_threads` と読込みのワーカー数に反映します。実際の値は結果の `limits.parallel_applied` に返します。指定が無い時は従来と同じ動きです。停止後の窓の再開での自動再開（U573 の分割実行との結合）は、まだ行っていません。
  - 試験（`test_headroom_training.py`）: `test_stop_decision_stops_training`・`test_disabled_runs_to_end`・`test_throttle_keeps_running`。
- 試験（`core/cmd/mods/train/test_headroom.py`）: `test_outside_window_stops`・`test_inside_window_wraps_midnight`・`test_disabled_ignores_window`・`test_low_headroom_reduces_threads_min_one`・`test_never_exceeds_busy_threads`・`test_parallel_limited_by_free_cores`・`test_no_cpu_headroom_pauses`・`test_no_ram_headroom_pauses`・`test_unknown_values_do_not_stop`・`test_schedule_needs_weekday`・`test_bad_arguments`・`test_pure_does_not_mutate_cfg`・`test_throttle_sets_threads_within_user_limit`・`test_stop_keeps_threads_and_marks`。

### 4c. 時間枠ごとの分割実行（U573）

実装状況（U573）:

- `core/cmd/mods/train/time_split.py` に純粋関数 `remaining_seconds`（今の枠の残り秒。`headroom.window_state` を 1 分ずつ進めて数え、曜日も日をまたぐごとに進める）、`steps_for_slice`（残り秒から保存の余裕を引いたステップ数）、`decide_slice`（次の動作）を足しました。`idle_window.py`・`headroom.py` は変えていません。
- `decide_slice` の動作: `done`（完了）、`wait`（枠の外。メモリに載せず退避する `evict` 真）、`save_and_stop`（枠の終わりの手前でチェックポイントを保存して止め、退避する）、`start`（最初の枠）、`resume`（チェックポイントがあり進捗が 1 以上の次の枠）、`run`（走行中の続行）。
- 拒否: `slice_seconds`・`seconds_per_step` が 0・負・真偽値・無限大、`total_steps` が 1 未満、`margin_seconds` が負の時は `ValueError`。開始と終了が同じ窓（長さ 0）は既存の `IdleWindowError`。
- 保存の余裕 `DEFAULT_MARGIN_SECONDS`（60 秒）は初期値で実測の根拠は無い（未確定）。
- 接続済み（U930）: 要求の `time_window`（`start`・`end`・任意の `weekdays`（0=月曜））を指定した時だけ、`trainer._train_body` が `checkpoint_every` の境界で `decide_slice` を呼びます。`wait`（枠の外）と `save_and_stop`（枠の終わりの手前）は、既存の停止の経路と同じく `save_checkpoint` で保存して止め、結果に `paused_by_window: true` を入れて返します（失敗としては扱いません）。次の枠で `resume: true` を渡すと、既存の resume の経路で続きから進みます。時間枠が無い時は従来と同じです。`time_window` を使う時は `checkpoint_every` を 1 以上にしてください。試験は `test_window_loop.py` です。Go の MOD からの指定と、枠の外での退避（`evict`・`spill.py`）は、まだ接続していません。
- 試験: `test_time_split.py` の 9 件（枠の内外・無効時の無制限・曜日の繰り上がり・終わりでの停止・次の枠での再開・完了・`slice_seconds` の上限・0 や負の拒否・余裕の誤り）。`test_time_split_edges.py` は、枠の端（22:00 は含み、06:00 は含まない）・日付をまたぐ残り・月曜=0 の繰り上がり・余裕ちょうどの保存を端の値で固定します（U963）。

### 5. 利用者への見せ方

- 状態は、次の 3 つを持ちます: 走行中、一時停止中（理由つき）、待機中（時間帯の外・使われている・資源が足りない）。
- 止まった理由は、「利用者の操作を検知」「時間帯の終了」「余った資源が不足」「検知が取れない（安全側で停止）」を区別して記録します。
- 表示場所は、チャット画面の資源の表示（U401）です。今ある `GET /resources` のキー（`ram_free_bytes`・`vram_free_bytes`・`cores`・`alternatives`）は変えず、状態と理由は別のキーとして足す案です。キーの名前と、状態を保存する場所は未確定です。
- 認証の扱いは U401 に合わせます（接続元がループバックの時だけ答える）。
- 検知した入力の内容（押したキーなど）は、読まず、残しません。読むのは最終時刻だけです（個人情報への配慮）。

### 6. 未確定のこと

- 操作の判定の閾値（入力の無音の秒数・CPU の割合・平滑化）と、OS ごとに取れる範囲の実機確認。
- Wayland・画面の無い環境での入力の検知の方法。
- 時間帯の設定名と保存場所、夏時間の扱い。
- 止めるまでの遅れの上限（30 秒の案）が、実際のステップの長さで守れるか。
- 再開までの待ち時間、頻繁な停止と再開の抑え方。
- 余裕の割合と、学習自身の使用分の除き方。
- 走行中の上限の動的な変更（`threads` の再適用）。
- GUI へ出す状態のキーの名前と、保存場所。
- 実装済み（U421 の最小版）: `core/cmd/mods/train/idle_window.py` と op `idle_window_check`（試験は `test_idle_window.py`）。判定関数 `decide` は時刻（0 時からの分）と最終入力からの経過秒を引数で受けます。
- 実装で決めたこと: 設定名は `idle_enabled`（op では `enabled`）・`idle_window_start`・`idle_window_end`（HH:MM。終了が開始より前なら日またぎ。開始は含み終了は含まない）・`idle_threshold_seconds`（既定 300 秒の初期値）・`idle_allow_without_detection`（既定 false）です。時間帯は曜日ごとではなく毎日同じです。検知が取れない時（`None`）は、明示の許可と時間帯の両方がある時だけ走らせ、それ以外は `no_detection` で印を立てたままにします。無効の時は印に触れません。印の作成は `atomic_write` です。入力の最終時刻は `xprintidle` があれば読み、無ければ取れないものとして扱います。
- 試験との対応: 時間帯の境界・日またぎ・安全側・印の作成と除去・op の拒否は `test_idle_window.py` で、時刻を固定して確かめています。
- 実装済み（U477）: 読取り関数の差し替えです。`idle_window_check(req, idle_reader=None, lock_reader=None, cpu_reader=None)` は、最終入力の読取り（既定は `read_idle_seconds`）、画面ロックの読取り（既定は読まない）、CPU 使用率の読取り（既定は読まない）を受け取ります。読取り関数が例外を投げた時や型の違う値を返した時は、取れなかったもの（None）として扱います。
- 実装で決めたこと（U477）: 画面がロック中（真）なら、入力の閾値を待たずに走らせ、理由は `locked` です。ロックが取れない時は止めます（理由は `no_detection`。設計の「取れない時は使わない」より安全側に倒した点です）。CPU は、入力の閾値で使用中と判定されなかった時だけ見ます。取れない時は止めます（`no_detection`）。上限以上なら止めます（`cpu_busy`）。上限の設定は `idle_cpu_threshold_percent`（既定 20。初期値で実測の根拠は無い・未確定）です。読取り関数を渡さない時は、判定は従来と同じです。出力には `locked` と `cpu_percent` を足します（読まなかった時は None）。op では、読取り関数の代わりに要求の `locked` と `cpu_percent` の値を読みます。
- 試験: `test_idle_inputs.py`（偽の読取り関数だけを使います。差し替えの順序、ロックの真・偽・取れない時、CPU の上限と取れない時、印の立て外し、op の経路）。
- 実装済み（U506）: Linux の実読取り `read_screen_locked`（`loginctl show-session` の `LockedHint`。`XDG_SESSION_ID` が無い・コマンドが無い・失敗は None）と `read_cpu_percent`（`/proc/stat` を 0.2 秒あけて 2 回読んだ差。読めない・合計が増えない時は None）です。`idle_window_check` は、要求の `os_readers` が真で、読取り関数も要求の値も無い項目だけ、これらを使います。省略時は従来どおり読みません（既存の呼び出しの挙動を変えないため）。読めない時は None で、`decide` が止めます（`no_detection`）。学習自身の CPU 使用分は除いていません（未確定）。試験は `test_idle_linux_readers.py` です。
- 実装済み（U512）: OS ごとの最終入力 `read_idle_seconds_os`（`platform.system()` で振り分け）。Windows は `GetLastInputInfo`、macOS は `ioreg` の `HIDIdleTime`（ナノ秒）、Linux の Wayland（`WAYLAND_DISPLAY` があり `DISPLAY` が無い）は GNOME の IdleMonitor（`gdbus`）、それ以外の Linux は `xprintidle` です。読めない・例外・負や数でない値は None で、判定が安全側（止める）に倒します。要求の `os_readers` が真で `idle_reader` が無い時だけ使い、既定は従来の `xprintidle` です。実際の Windows・macOS では未確認で、試験は読取りの呼出しの差し替えで行います（`test_idle_os_readers.py`）。Wayland は GNOME 以外の共通の取得口が無く、None になります（未確定）。
- 実装済み（U513）: 曜日ごとの時間帯 `idle_schedule`（`[{days: [0〜6, 0=月曜], start, end}]`。既定は無く、無ければ制限なし）。終了が開始より前の枠は、始まった日の枠として翌朝の終了まで続きます。`idle_window_start`・`idle_window_end` も指定した時は両方を満たす時だけ走らせます。再開までの待ち時間 `idle_resume_wait_seconds`（既定 0）は、停止中（`pause_file` の印がある、または要求の `resuming` が真）からの再開の時だけ、入力の閾値に足します。足りない間の理由は `resume_wait` です。画面ロック中は待たずに走らせます。曜日は要求の `weekday` で固定でき、省略時は現在の曜日です。試験は `test_idle_schedule.py` です。
- 実装済み（U515）: 監視の常駐 `idle_daemon.IdleMonitor`（`start`・`stop`・`tick`・`status`）。周期（既定 30 秒・下限 1 秒。初期値で実測の根拠は無い）で `idle_window_check` を呼びます。既定の常駐は止まっていて、明示の `start` だけが動かします（再開も `start`）。判定が失敗した時は誤りを数え、`enabled` かつ `pause_file` があれば印を立てて止めます。`GET /resources` に `idle_monitor`（`running`・`interval_seconds`・`ticks`・`errors`・`last_at`・`last_error`・`last` の `run`・`reason`・`now`）を足しました（既存のキーは変えず、`pause_file` のパスは出しません）。GUI（`gui/chat/app.js`）は資源の行に「アイドル監視: 停止中／動作中」を足します。キーが無い従来の応答では何も足しません。試験は `test_idle_daemon.py` と `tools/gui/test_chat_app.js` です。
- 常駐の監視での `poll_gpu` の呼び出し: 接続済み（U601）。`IdleMonitor(modes=...)` に資源の制御（`ResourceModes`）を渡すと、`tick` ごとに `poll_gpu` を 1 回呼び、GPU 使用中（`yielded`）は判定の結果を `run` が偽・`reason` が `gpu_busy` に変えて窓を閉じます。`modes` が無い時は従来と同じです。試験は `test_idle_gpu_poll.py` です。
- 常駐を起動する経路: serve の op（U541）に加え、CLI の `idle_start`・`idle_stop`・`idle_status` も接続済み（U603）です。どちらも `idle_daemon.start_from_request`・`stop_default` を呼びます。
- 接続済み（U610・U611）: Windows・macOS の画面ロックと CPU の読取りです。`read_screen_locked`・`read_cpu_percent` が `platform.system()` で振り分けます（Linux の動作は変えません）。macOS は `ioreg -r -d1 -c IOUserClient` の `CGSSessionScreenIsLocked` と `top -l 1 -n 0` の `CPU usage` 行（100 − idle）、Windows は `tasklist` に `LogonUI.exe` があればロック中、CPU は PowerShell の `Get-Counter '\Processor(_Total)\% Processor Time'` の値です。解析は出力文字列を受ける純関数（`parse_macos_locked` ほか）で、読取りはタイムアウト付きで、失敗は None（`decide` が安全側で停止）です。**実機での動作は、この環境に macOS・Windows が無いため確認していません。確認したのは固定のサンプル出力による試験（`test_os_readers_parse.py`）だけです。**

## 資源の設定（U396）

要約: 応答を待つ間の CPU の優先度、応答時だけ使うか使い切るか、他の作業が GPU を使う時の退避を、設定で選べるようにしました。実装は `core/cmd/mods/train/resource_modes.py`（試験は `test_resource_modes.py`）で、`resources.py`（U400）の `apply_limits` は変えていません。学習と応答への接続（U450）は下の「接続（U450）」に書きました。実測はまだで、未確定です。

### 設定

| キー | 意味 | 範囲 | 既定 |
| --- | --- | --- | --- |
| `serve_mode` | `limited` は応答中だけ `busy_*` を使い、待機中は `idle_*` に下げます。`full` は切り替えず、常に使い切ります。 | `limited` か `full` | `limited` |
| `idle_nice` | 待機中に、開始時の優先度へ足す量です。 | 0 から 19（合計は 19 まで） | 10 |
| `busy_nice` | 応答中に、開始時の優先度へ足す量です。0 で開始時の値に戻します。 | 0 から 19 | 0 |
| `idle_threads` | 待機中の CPU スレッド数です。 | 1 から 1024 | 1 |
| `busy_threads` | 応答中の CPU スレッド数です。0 はコア数にします。 | 0 から 1024 | 0 |
| `yield_when_gpu_busy` | 他の作業が GPU を使う間、`pause_file` を立てて学習を止めます。 | 真偽値 | 無効 |
| `gpu_busy_min_mb` | 他のプロセスが GPU の記憶をこの量以上使う時を「使用中」とみなします。 | 1 以上 | 256 |

- 不正な値（`serve_mode` の綴り違い・範囲外・型違い・真偽値の整数扱い）は、黙って直さず `ResourceModeError` で拒否します。
- nice の戻し方: 優先度は絶対値ではなく、開始時の値からの増分で決めます。上げる方向は常に許されますが、戻す方向は権限が無いと OS が拒否します。その時は例外にせず `warnings` に残し、既存の `apply_limits` と同じく学習や応答は止めません。
- 退避の動き: `yield_when_gpu_busy` が有効な間、`poll_gpu` を周期で呼びます。使用中なら `pause_file` を立て、既存の `pause_requested` の仕組みがチェックポイントを残して止めます。使われなくなったら、自分が立てた印だけを外します。時間帯の判定（U421）など他が立てた印は外しません。
- 検知の方法: `nvidia-smi --query-compute-apps=pid,used_memory` で、自分以外の計算用プロセスの使用量を読みます（読むのは番号とメモリ量だけ）。`nvidia-smi` が無い・失敗した時は検知できないものとし、`yield_when_gpu_busy` は有効にせず警告します。`pause_file` が空の時も、止める手段が無いため無効のままで警告します。途中で検知できなくなった時は、印を変えず警告だけ残します。
- 退避の範囲: 今の退避は「学習を止めてチェックポイントを残す」までです。VRAM と RAM は、止まったプロセスが終了する時に解放される前提で、プロセス内で VRAM を解放し続ける仕組みは持ちません。

### 接続（U450）

- 学習: 要求の `resource_modes`（上の表の項目を持つ辞書）がある時だけ、`trainer.py` の学習ループが `GPU_POLL_EVERY`（10 反復）ごとに `poll_gpu` を呼びます。使用中なら `pause_file` が立ち、直後の既存の `pause_requested` が、チェックポイントを残して `paused` で戻します。`pause_file` が空、または GPU の使用を検知できない時は退避が無効のまま警告（`warning`）になります。`resource_modes` が無い時は検知を一度も呼ばず、結果も `config.json` も今と同じです。`config.json` には `resource_modes` を書きません。
- 応答: `serve_main.build_server` の引数 `modes`（`ResourceModes`）がある時だけ、起動時に `on_idle`、POST の前に `on_busy`、後（例外時も）に `on_idle` を呼びます。認証より内側なので、認証に失敗した要求では切り替えません。起動口は環境変数 `OLL_SERVE_RESOURCE_MODES`（JSON）で受け取り、無ければ何もしません。
- 印を外す側: 学習が `paused` で戻った後は、印を外すのは呼び出し側（時間帯の判定や利用者）です。学習中に GPU が空いた時だけ、自分が立てた印を `poll_gpu` が外します。
- 試験: `test_resource_wiring.py`（呼び出しの順序・使用中の一時停止・設定が無い時の不変・誤った設定の拒否）。
- 未確定: 検知の間隔（10 反復）の根拠は無く、`nvidia-smi` の呼び出しの負荷も未測定です。応答の同時処理中は、最初の応答の終了で `on_idle` が呼ばれます（`serve_common.slot` で同時は 429 にしているため、実害は小さい見込みです）。

### 資源検出の接続（U822・U902）

- 要約: AMD・Apple・Windows の資源を、`hardware.detect` の結果に接続しました。Linux の結果の形（キーと値の型）は変えません。実装は `hardware.py`（`detect`・`_platform_resources`・`_amd_vram_free`）と `user_profile.py`（`detect_platform_resources`・`read_amd_vram_total` ほか）です。
- 読む資源: Windows は `GlobalMemoryStatusEx` の RAM 総量、Apple は `sysctl -n hw.memsize` の RAM 総量、AMD は `rocm-smi --showmeminfo vram` の VRAM の総量と使用量です。
- 入れ方（取れた時だけ）:
  - `ram_bytes`: Windows・Apple の RAM 総量が取れた時だけ、`/proc/meminfo` の値の代わりに入れます。
  - `vram_bytes`: NVIDIA の空き（torch）が 0 で、AMD の総量と使用量の両方が取れた時だけ、「総量 − 使用量」（0 未満は 0）を入れます。
  - どちらも取れない・例外になった時は、従来の既定の経路（Linux の `/proc/meminfo`、VRAM 0）に戻します。例外で `detect` を止めません。
- 空きの取得（U905）: Windows は `GlobalMemoryStatusEx` の `ullAvailPhys`（総量と同じ呼出しで取る）、Apple は `sysctl` の `vm.page_free_count` と `hw.pagesize` の積を読みます。`ram_bytes` は、空きが取れた時は空き（総量を上限にする）、取れない時は総量のままです（既定への後退）。Linux は従来どおり `/proc/meminfo` の MemAvailable です。
- 注意: Apple の空きは空きページだけを数えるので、解放できるキャッシュは含まず控えめに出ます。Windows の `ullAvailPhys` はキャッシュ分を含みます。どちらも実機では未確認です（未確定）。
- 試験: `test_hardware_platforms.py` が `detect_platform_resources` と AMD の総量の読取りを差し替え、Linux の不変・AMD の VRAM・Apple と Windows の RAM・失敗時の既定への復帰を確かめます。`test_free_memory_platforms.py` は Windows の空き（1 回の呼出し・総量を上限）、Apple の空き（取れない時は総量へ戻す）、extra_out を渡さない既存の呼出しの不変、Linux の不変を確かめます。実機の AMD・Apple・Windows では未確認です。
- rocm-smi の回数（U906）: `detect` は `rocm-smi --showmeminfo vram` を 1 回だけ呼びます。使用量と総量は同じ出力から `read_amd_vram` が取り、総量は `extra_out`（`detect_platform_resources` の任意引数）経由で `hardware` に渡します。結果の形（キーと値の型）は変えません。試験は `test_detect_rocm_once.py` です。
- 未確定: 総量を使う判定の精度は未測定です。

### 未確定のこと

- 既定値（`idle_nice` 10・`idle_threads` 1・`gpu_busy_min_mb` 256）は初期値で、実測の根拠はありません。
- Linux の `setpriority` は呼んだスレッドだけに効きます。サーバーの全スレッドへ効かせる方法（別プロセスにするか、スレッドごとに適用するか）は未確定です。
- 画面描画だけの GPU 使用は計算用プロセスに出ないため拾えません。
- AMD・Apple・Windows の資源の検知は `user_profile.py` に実装しました（AMD は `rocm-smi` の VRAM 使用量、Windows は ctypes の `GlobalMemoryStatusEx` の RAM 総量、Apple は `sysctl hw.memsize` の RAM 総量。取れない時は None）。試験は外部コマンドと API を差し替えて行い、実機では未確認です。`hardware.detect` への接続は、下の「資源検出の接続（U822・U902）」に書きます（取れた時だけ値を入れ、取れない時は従来の既定に戻します）。
- `poll_gpu` を呼ぶ周期は U450 で接続済みです。`serve` への接続（応答の開始と終了で `on_busy`・`on_idle` を呼ぶ位置）は接続済み（U600）で、`test_serve_busy_hooks.py` が前後の順序と例外時を確かめます。GUI の設定画面との対応（gui-chat の資源の設定）も未実装です。
- 退避中に VRAM を実際に空ける（プロセスを残したまま解放する）方式は未確定です。

## 類型の追加 J〜O（U440）

要約: 既存の A〜I は、資源（VRAM・RAM・ストレージ）と用途で決めた 9 種類です。この節では、A〜I で区別できない利用者を洗い出し、新しい類型を J〜O の 6 種類として足します。A〜I は書き換えず、新しい類型は、資源の類型（A・B・C・I）と意図の類型（D〜H）の上に重ねる「条件の類型」として扱います。合計は 15 種類です。この節の値は設計上の初期値で、実測で確かめたものではありません。実測が要るものは「未確定」と書きます。この節は設計だけで、実装はまだありません。

### 1. 欠けている利用者の洗い出し

A〜I が前提にする軸は、資源の量（VRAM・RAM・ストレージの空き）と、やりたいこと（学習・推論・並行作業・夜間・長時間）です。次の軸は、A〜I のどれでも区別できません。

| 軸 | 欠けていた利用者 | A〜I で足りない理由 |
| --- | --- | --- |
| 共有 | 複数人で 1 台を共有する | A〜I は PC を 1 人が使う前提で、他の利用者の作業と、退避先・成果物の置き場所が重なる |
| 電源 | ノート PC で電源に依存する | 資源の量が同じでも、電池で動く間は止める必要があり、E・G の「他の作業の邪魔をしない」とは理由が違う |
| 用途 | 学習結果を受け取って使うだけで、学習しない | F は推論の常駐だが、学習の設定（退避・pause・規模の見積もり）を前提にしている |
| 時間帯 | 学習は夜間だけ、推論は昼に行う | G・H は 1 つの値の組しか持たない。時間帯ごとに別の値の組が要る |
| ネット | 回線が不安定で、モデルの取得を途中で止める | 既存の類型は、取得を扱わない。途中で切れても続きから取り直す必要がある |
| ストレージの種類 | 外付けストレージだけで学習する | C・I は退避先を内蔵と同じに扱う。外付けは抜かれる・遅い・つなぎ直すことがある |

重なる候補の整理は次のとおりです。

| 候補 | 扱い | 理由 |
| --- | --- | --- |
| ストレージの空きが少ない | 新しい類型にしない | 値（チェックポイントの数・退避の上限）の警告で足りる。U412 の規則 4 の閾値で C に入らない側は、既存の拒否に任せる |
| 学習を他人の PC に任せる（遠隔） | 新しい類型にしない | 通信と認証の設計が別で、この文書の範囲（資源の制約）を超える |
| 大容量 VRAM・RAM・ストレージが十分にある | 新しい類型にしない | A と H で足りる |
| 夜間だけ使う（G と同じ軸） | M に含める | 時間帯の値は U411 の設定を共用する |

### 2. 追加した類型の表

| 類型 | 想定する利用者 | 既定で変えるもの | 利用者が上書きできる範囲 | 未確定 |
| --- | --- | --- | --- | --- |
| J. 共有機 | 複数人で 1 台を共有し、他の人の作業を妨げたくない人 | threads は 0.25、nice は 10、ram_limit_mb は 0.3、pause は有効。退避先と成果物は利用者ごとの別フォルダ | threads は 0.5 まで警告なし。それ以上は警告。nice は 0〜19。退避先は利用者が指定 | 他の利用者の使用の検知方法、フォルダの権限の既定、利用者ごとの上限の割り当て |
| K. 電池のノート PC | 電源に依存するノート PC で、電池の間は消費を抑えたい人 | 電池で動く間は threads を 0.25、nice を 10、pause を有効にし、電池の残りが閾値未満で止める。電源につながる間は資源の類型の値に戻す | 電池でも続ける（警告つき）。閾値の変更。電源の検知を使わない | 電池の残りの閾値（初期値 20%）、電源の検知が取れない環境、電源の切り替えでの再開の待ち時間 |
| L. 受け取るだけ（推論のみ） | 学習結果を受け取って使うだけで、学習しない人 | 学習の設定を使わない。threads は 0.25、nice は 5、ram_limit_mb は 0.3、pause は無効、退避は無効。規模の上限は推論に要る分（重みだけ）から決める | 学習を有効にすると、資源の類型（A・B・C・I）へ戻る。threads・nice・RAM の上限は F と同じ範囲 | 推論の必要量の概算（U398 は学習用）、受け取る成果物の検証の範囲 |
| M. 夜は学習・昼は推論 | 夜間だけ学習し、昼は小さいモデルを使う人 | 夜間は H の値（threads 0.75・nice 0・ram_limit_mb 0.7・pause 必須）、昼は F の値（0.25・5・0.3）。時間帯は `idle_window_start`・`idle_window_end` を共用する | 時間帯、夜間と昼のそれぞれの値。昼にも学習を許す（警告つき） | 切り替えの時刻で走行中の学習をどう止めるか（pause の扱い）。上限の切り替えは U831 で実装済みで、走行中に変わるのは `idle_nice`・`idle_threads`・`gpu_busy_min_mb` だけです（`ram_limit_mb` は変わりません） |
| N. 不安定な回線 | 回線が切れやすく、モデルの取得を何度も止める人 | モデルの取得を続きから再開できる形にする（途中のファイルを残し、完了で置き換える）。再試行は 5 回（初期値）、間隔は 2 倍ずつ伸ばす。取得の途中でも他の値は変えない | 再試行の回数と間隔、取得の中止、取得先の指定。完全に手元のファイルだけにする | 取得の仕組みが現状あるか、取得の検証（ハッシュ）の方式、回線の状態の検知 |
| O. 外付けストレージ | 外付けストレージだけで学習し、抜き差しがある人 | C の値（threads 0.5・nice 10・ram_limit_mb 0.5）に合わせる。チェックポイントは内蔵に、退避と大きな成果物は外付けに置く案。外付けが抜けたら、チェックポイントを保存して止める（pause）。退避は提案だけで、自動で有効にしない | 退避先とチェックポイントの置き場所。外付けにチェックポイントを置く（警告つき） | 取り外しの検知、つなぎ直した後の再開、速度の実測 |

### 3. 判定の規則

追加した類型は、U412 の「類型は 2 段で決める」に、3 段目として重ねます。資源の類型（A・B・C・I）と意図の類型（D〜H）を決めた後で、次の条件を調べ、当てはまるものを重ねます。J〜O は資源の類型と排他ではなく、重ねられる類型です。

| 順 | 条件 | 重ねる類型 | 取れない時 |
| --- | --- | --- | --- |
| 1 | 電池のある機器で、電源につながっていない（Linux は `/sys/class/power_supply` の電池と電源の状態） | K | 電池が無い・読めない時は K にしない。電池の機器と分かっていて電源だけが読めない時は、電池で動くとみなす（安全側） |
| 2 | 他の利用者のログイン中のセッションが 1 つ以上ある | J | 読めない時は J にしない。利用者が選べる |
| 3 | `spill_dir` または `storage_path` が、取り外せるデバイス上にある（Linux は `/sys/block/<名前>/removable` が 1、または接続が USB） | O | 判定できない時は O にしない。利用者が選べる |
| 4 | 利用者が「推論のみ」を選ぶ | L | 機器からは分からないので、利用者が選ぶ。選ばない時は L にしない |
| 5 | 利用者が、夜間と昼で別の値を選ぶ（時間帯の設定がある） | M | 同上 |
| 6 | 利用者が「回線が不安定」を選ぶ | N | 回線の状態は機器から分からない。取得の失敗の回数で提案する案（未確定） |

- 閾値は初期値です。電池の残り 20%・再試行 5 回・threads 0.25 などは、この設計で置いた値で、実測の根拠はありません。
- 既存の類型と重ならない理由は、J〜O がそれぞれ別の軸（共有・電源・用途・時間帯・ネット・ストレージの種類）だけを変え、資源の量の区切り（U412 の VRAM 12 GB・RAM 8 GB と 4 GB・ストレージ 50 GB）には触れないからです。
- 複数の類型が重なる時は、厳しい側の値を採ります。threads と ram_limit_mb は小さいほう、nice は大きいほう、pause は有効が 1 つでもあれば有効にします。ただし、L が重なる時は学習の設定を使わないので、他は推論の値だけを使います。
- 重ねた結果は、U422 の `profile_defaults` と同じ結果（`type`・`defaults`・`effective`・`warnings`）の形で返す案です。`type` には、重ねた類型を並べます。入力に足すキーの名前は未確定です。

### 4. 未確定のこと

- 電源・共有・取り外せるデバイスの判定は、Linux 以外（Windows・macOS）の取り方が未確定です。`detect()` に足すか、別の関数にするかも未確定です。
- J の他の利用者の使用の検知と、K の電池の閾値、N の取得の仕組みは、実測と実装の確認が要ります。
- M の走行中の切り替えは、再開のたびに決め直す方式は使いません。U831 で、checkpoint の間隔の境目ごとに設定を読み直し、変わった上限（`idle_nice`・`idle_threads`・`gpu_busy_min_mb`）を次の区間から適用する方式にしました（詳細は、この節の最後の箇条書きを参照）。
- 15 種類のうち、重ねる実装は L・M・N（U464）と、検知の関数は J・K・O（U465）です。J・K・O を `profile_defaults` の既定へ重ねる接続は U504 で実装しました（5.4）。M の走行中の切り替えは、U831 で実装しました。学習は checkpoint の間隔（`checkpoint_every`）の境目ごとに、`ResourceModes` が発行した上限（`idle_nice`・`idle_threads`・`gpu_busy_min_mb`）の版を読み、変わった時だけ次の区間から適用します（`reread_live_modes`・`ResourceModes.reload`、試験は `test_resource_modes_live.py`）。不正な値は `ResourceModeError` で拒否し、今の上限のまま続けます。

### 5. 実装（U464・U465）

要約: L・M・N は利用者が選び、`user_profile.py` の `profile_defaults` に `profile_types` として重ねます。J・K・O は機器から判定し、`profile_detect.py` の検知関数で読みます。どちらも、読めない時は重ねません（False）。

#### 5.1 重ねる規則（U464）

| 項目 | 規則 |
| --- | --- |
| 入力 | `profile_types`（L・M・N の文字列の配列、省略可）。未知の型・重複・配列でない形は拒否する |
| 値の合成 | threads と ram_limit_mb は、0 を除いた最小（0 は取れない・無制限なので使わない）。nice は最大。pause は一つでも有効なら有効 |
| L | 基の値（学習の設定）を使わず、L の値（0.25・nice 5・RAM 0.3・pause 無効）と、M を重ねた時の昼の値だけで合成する。学習の意図（D〜H）と L は同時に指定できない（拒否） |
| M | 基の値と、夜の値（H の 0.75・0・0.7・pause 有効）と昼の値（F の 0.25・5・0.3・pause 無効）を合成する |
| N | 既定の値を変えない。取得の再開は別の作業で未確定 |
| 型の名前 | 基の類型（L が無い時）の後ろに、重ねた型を L・M・N の順で並べる（例 `AM`・`CN`・`LMN`）。入力の順には依らない |
| 退避の案内 | C・I に L を重ねた時は出さない（基の学習の設定を使わないため） |
| 上書き | 重ねた後の値に、`overrides` の範囲検査と警告を適用する |

実装: `overlay_types`・`combine_strict`（`user_profile.py`）。試験: `test_profile_overlay.py`。

#### 5.2 機器からの検知（U465）

| 類型 | 判定 | 読めない時 |
| --- | --- | --- |
| J | utmp（既定 `/run/utmp`）のログインのセッションに、自分以外の利用者が一人でもいる。自分の名前が取れなければ False | False |
| K | 電池（`type` が Battery）があり、電源（Mains・USB）の `online` が 0（電源につながらない）。電池は分かるが電源の状態が読めない時は、電池で動くとみなして True | 電源の一覧や電池が読めない時は False |
| O | 指定のパスのデバイスが、`/sys/block/<名前>/removable` が 1、または sysfs の実体のパスに `usb` を含む | マウント表か sysfs が読めない時は False |

実装: `detect_other_sessions`・`detect_on_battery`・`detect_removable`（`profile_detect.py`）。読み取りは関数の引数で差し替えられ、試験は偽の値で行う（`test_profile_detect.py`）。`hardware.py` は変更しない。

#### 5.4 検知結果の接続（U504）

- `profile_defaults` に、要求の `detect_profile`（真偽値。省略は偽）を足しました。真の時だけ `detect_conditions` が J・K・O を検知し、既定に重ねます。省略時は検知しないので、既存の呼び出しの結果は変わりません（試験用に `detected` を直接渡せます）。
- 重ねる値は、J が 0.25・nice 10・RAM 0.3・pause 有効、K が 0.25・nice 10・RAM 0.5・pause 有効、O が C の値（0.5・10・0.5・有効）です。基の値と厳しい側で合成します（5.1 と同じ）。型の名前は、基の型の後ろに J・K・O の順で足します（例 `AJK`）。
- 検知が None（読めない）・偽・例外の時は、重ねず既定のままです。O の判定の場所は `storage_path`、無ければ `spill_dir` で、どちらも無ければ検知しません（None）。推論のみ（L）の時は、学習の設定を使わないので重ねません。
- 試験: `test_profile_overlay_jko.py`。

#### 5.3 未確定（U464・U465）

- utmp の配置は glibc（x86_64）の想定です。他の配置の環境での読み取りは、実機で確かめていません。
- K の電池の閾値（初期値 20%）と、電源の切り替えでの再開の待ち時間は、この実装に含めていません。
- Windows・macOS の取り方は未確定です。K の RAM 割合は設計書に値が無く、C と同じ 0.5 を置きました（初期値・未確定）。
- L の推論の必要量（重みだけの概算）は未確定で、RAM の上限は割合で決めています。
- M の夜と昼の切り替えでは、走行中の上限（`idle_nice`・`idle_threads`・`gpu_busy_min_mb`）は U831 で次の区間から切り替わります。`ram_limit_mb` は開始前の見積もりだけに使うため、走行中には変わりません。切り替えの時刻で走行中の学習を止めるかどうか（pause の扱い）は未確定です。

## 設計と実装の順

1. 類型を確定する（この文書）。
2. 設定項目を、類型ごとに必要なものへ割り当てる（上の表）。
3. 各設定の中身を設計する（既定値・上書きの範囲・保存場所）。
4. 実装する。既に実装済みのもの（機器の判定 U398、資源の上限と一時停止 U400、時間の見積もり U399、チャットの資源表示 U401）は、この表に合わせて接続する。

## 残っていること

- 退避先は、設計済み（U410）で、最小版を実装済み（U420: `spill.py`・op `spill_check`）。`train` への接続と実測は残っている。
- 夜間・アイドル時のみは、設計済み（U411）で、判定と印の操作を実装済み（U421: `idle_window.py`・op `idle_window_check`）。常駐の監視、余った資源の使用、実測は残っている。
- 類型ごとの既定の組み合わせは、設計済み（U412）で、実装済み（U422: `user_profile.py`・op `profile_defaults`）。実測が要る値は、その節の「未確定のこと」に残している。

## 資源の設定欄と配信の資源（U488・U490）

要約: 内製チャットの設定欄に、資源の設定（serve_mode・on_busy・on_idle・poll_gpu）を出しました。既定の値は U396 の表と同じです。配信の capabilities は、GET /resources と同じ内容の `resource_modes` を返し、取れない時は省きます。設定欄の値は検査して起動時の JSON として表示するだけで、`POST /package` の本文には含めません。実装は `gui/chat/app.js`（設定欄）と `core/cmd/mods/train/serve_package.py`（capabilities）です。

### 設定欄の項目

| 画面の項目 | 設定のキー | 範囲 | 既定 |
| --- | --- | --- | --- |
| serve_mode | `serve_mode` | `limited` か `full` の語だけ | `limited` |
| on_busy | `busy_nice`・`busy_threads` | 0 から 19・0 から 1024 | 0・0 |
| on_idle | `idle_nice`・`idle_threads` | 0 から 19・1 から 1024 | 10・1 |
| poll_gpu | `yield_when_gpu_busy`・`gpu_busy_min_mb` | 真偽・1 から 1048576 | 無効・256 |

### 決めたこと

- on_busy・on_idle・poll_gpu は、`ResourceModes` の同名の操作の名前を画面の項目名に使い、その中の設定のキーを並べました。
- 既定は `gui/chat/app.js` の `RESOURCE_DEFAULTS` に一か所で持ち、`resource_modes.DEFAULTS` と同じ値であることを `test_serve_package.py` で突き合わせます。`GET /resources` 自体には既定が無いため、既定の出どころは `resource_modes.DEFAULTS` です。
- 誤った値（語が未知・範囲外・小数・空・真偽でない値）は、その欄に `aria-invalid` を付け、起動時の JSON に入れません。表示は直前の正しい値のままです。
- 送らない理由: `POST /package` の許す項目（`ALLOWED`）に資源の設定を足すと、既存の配信の受け付けが変わるため、この単位では送りません。配信の起動時は環境変数 `OLL_SERVE_RESOURCE_MODES`（U450）で受けるので、画面の JSON をそのまま使えます。
- capabilities の `resource_modes` は `serve_main.resources_doc()` の結果（`ram_free_bytes`・`vram_free_bytes`・`cores`・`alternatives`）です。`serve_main` は本モジュールを読むため、循環 import を避けて呼び出し時に読みます。例外が出た時は省きます（従来の応答と同じ）。
- 画面は `resource_modes` があるときだけ設定欄を出し、無い従来の配信では隠します。設定欄には「この機の目安」として空き RAM と空き VRAM を一行出します。

### 試験

| 仕様 | 試験 |
|---|---|
| capabilities が resource_modes を返す | `test_capabilities_returns_resource_modes` |
| 取れない時は省き、他の項目は従来どおり | `test_capabilities_omits_resource_modes_when_unavailable` |
| 実際の値は GET /resources と同じキーを持つ | `test_capabilities_resource_modes_has_get_resources_keys` |
| 画面の既定は resource_modes.DEFAULTS と同じ | `test_chat_defaults_match_resource_modes` |

- 画面の動き（欄の表示と隠し、既定の JSON、誤った値を入れないこと、送信の本文に資源の設定を含めないこと）は、ブラウザの試験で確かめました。ただし、その試験は `tools/gui/test_chat_app.js` に入れる必要があり、この単位の変更範囲外のため、リポジトリには入っていません。次の単位で追加します（未対応）。

### 未確定のこと

- 設定を実行中の配信へ届ける方法（起動し直しなしで変える方法）は未確定です。今は起動時の JSON として使います。
- 画面の項目名（on_busy・on_idle・poll_gpu）は、この単位で決めた名前です。

実装状況（U710・U711・U712）: 空き時間の学習は、op `idle_start`・`idle_stop`・`idle_status` と学習画面のボタンから始める・止める形で公開しました。既定は停止のままで、押した時だけ動きます。失敗時の日本語の対処文は `user_hints.py` の表（符号 → 何が起きたか・何をすればよいか）で、メモリ不足・GPU の記憶の不足・容量不足・GPU が使えない・書き込めない を含みます。走行中の資源の設定の変更は `POST /ops/resource_set` と `ResourceModes.update` で行い、スレッド数・優先度・GPU 使用中の退避を、次の応答や待機を待たずに反映します。未接続の範囲は、RAM からの退避先の変更（`ResourceModes` の項目に無い）、常駐監視と学習の一時停止（pause_file）の接続、`resource_set` の変更の保存（再起動で起動時の設定に戻る）です。

## 学習画面の自動調整（U570）

要約: 学習画面で学習率の決め方を「自動」にすると、機器の判定（`profile_defaults`）と 1 ステップの時間（`timing`）から、学習率の候補・反復数・段階数を決め、既存の `tune.lr_search` を呼びます。試行の上限は時間枠から決め、上限を超える試行はしません。結果は最良の学習率と、その理由（候補数・使った時間）を日本語で表示し、lr 欄へ入れます。

### 決めたこと

- 入口は op `auto_tune`（`auto_tune.py`。`serve_main.LEARN_OPS` に追加し、`trainer.OPS` へは配信の入口で登録します）。`tune.lr_search` は変更せず呼ぶだけです。
- 候補は、類型が A・D・H・I なら 4 個（0.0003・0.001・0.003・0.01）、それ以外は小さい規模の既定の 3 個（0.001・0.003・0.01）です。
- 試行の上限は、時間枠（既定 10 分）の 8 割に、見積もり（延べ反復数 × 1 ステップの秒数 + 1 試行ごとの余り 1 秒）が収まる最大の反復数です。収まらない時は候補を中央寄りに減らし、1 候補でも 10 反復が入らなければ、日本語で拒否します。段階は 3 候補以上で 2 段階（早期終了）です。
- 機器の情報や時間が取れない時は、小さい規模の既定の候補（時間が取れない時は 40 反復）に戻し、その旨を `notes` に返して画面に出します。この場合、時間枠は守れないことがあります。
- 利用者の資源の値・機器の情報は保存しません。画面は結果を lr 欄に入れるだけで、`localStorage` へは書きません。

### 試験

| 仕様 | 試験 |
|---|---|
| 類型ごとの候補の数 | `test_auto_tune.py` の `test_small_type_gets_three_candidates_and_large_gets_four` |
| 見積もりが時間枠に収まる | `test_estimate_stays_within_the_budget` |
| 時間枠が短いと反復数が減り、さらに短いと候補を減らして拒否する | `test_shorter_budget_means_fewer_steps`・`test_tight_budget_drops_candidates_then_refuses` |
| 機器・時間が取れない時の戻しと注記 | `test_missing_profile_falls_back_with_a_note`・`test_missing_timing_uses_small_steps_and_says_so`・`test_op_falls_back_when_hardware_and_timing_fail` |
| lr_search を計画の上限で呼ぶ | `test_op_passes_the_planned_limits_to_lr_search`・`test_op_runs_lr_search_within_plan` |
| 資源の値を保存しない | `test_op_saves_nothing_about_resources` |
| 画面の選択・要求・表示・拒否・失敗 | `tools/gui/test_learn_auto.js` の 5 件（U570） |

### 未確定のこと

- 1 試行ごとの余り（1 秒）と余裕（8 割）は初期値で、実機での確認は未了です。
- 実行中の探索の中断（時間枠の途中打ち切り）は実装済みです（U662）。`auto_tune` は時間枠の秒数を `deadline_seconds` として `tune.lr_search` へ渡します。`lr_search` は、次の試行へ進む前に経過時間を調べ、時間枠を過ぎていれば止めて、ここまでに終えた試行から最良を選び、`stopped_by_deadline` を `true` にして返します。最初の 1 試行は必ず終えます。1 試行の途中では止めません（試行の長さは見積もりで抑えます）。試験は `test_search_deadline.py` です。

## 環境導入の画面（U561）

要約: 学習画面に「環境の導入（PyTorch）」の区画を足しました。計画の表示（`--dry-run`）は何も入れず、実行は確認の値が `true` の時だけ行い、出力は NDJSON で一行ずつ表示します。

### 実装状況（U561）

- 入口は op `env_setup`（`env_setup.py`。`serve_main.LEARN_OPS` に名前を足し、`trainer.OPS` へは既存の `setdefault` の並びで登録します）。`mode` は `plan` か `run` です。
- スクリプトは `tools/setup_train_env.sh` の固定の場所だけです。要求からパスは受けません。`bash` を配列の引数で起動し、シェルを通しません。渡す引数は `--dry-run`（計画のみ）と `--force`（真偽値のときだけ）に限ります。
- `plan` は常に `--dry-run` を付けて起動し、出力の行を返します（何も入れません）。
- `run` は `confirm` が真偽値の `true` でなければ、起動せずに拒否します（文字列 `"true"`・`1` も拒否）。起動後は出力の一行ごとに EVENT 行を出し、`stream: true` の NDJSON として画面へ逐次届きます。結果は `exit_code`・`ok`・`line_count` です。終了コード 3（GPU は見つかったが CUDA が使えない警告）も、そのまま `ok: false` で返し、画面が出力の確認を促します。
- 画面は、確認の欄にチェックが無いと実行の要求を作りません（`validateEnvSetup`）。出力は `textContent` で入れます。

| 仕様 | 試験 |
|---|---|
| 計画は `--dry-run` を付ける・`--force` でも外さない | `test_env_setup.py` の `test_plan_passes_dry_run_and_returns_lines`・`test_plan_never_runs_without_dry_run` |
| 確認なしでは起動しない | `test_run_without_confirm_does_not_start`・`test_op_rejects_unknown_mode_and_unconfirmed_run` |
| EVENT の逐次出力と終了コード | `test_run_streams_events_and_reports_exit` |
| 引数の注入・任意のパスの拒否 | `test_force_must_be_bool`・`test_script_path_is_fixed`・`test_missing_script_is_rejected` |
| 画面の計画・確認なし・確認ありの進捗 | `tools/gui/test_learn_env.js` の 4 件 |

実際の `apt`・`pip` を動かす試験はありません（偽のスクリプトで試します）。実機での導入の確認は未了です。

## llama.cpp の導入 op（U621）

要約: op `llama_cpp_setup`（`llama_cpp_setup.py`）は、`env_setup` と同じ二段構えで llama.cpp を取得して build し、`llama-cli`・`llama-tokenize`・`llama-perplexity` を作ります。`mode: plan` は実行する argv と固定の版を返すだけで、`mode: run` は `confirm` が真偽値の `true` の時だけ起動します。

- 版の固定: `PINNED_REVISION = 87fc32a540247fdf74e0f34ed534b6790ed2501b`。これは先に build に成功した取得済みのソース（`git rev-parse HEAD`）の sha です。取得先は `https://github.com/ggml-org/llama.cpp.git` だけで、要求からパス・URL・版は受けません（余計な項目は拒否）。
- インストール先: `~/.cache/open-llm-learner/llama.cpp`（プロジェクトのキャッシュ内の固定の場所。成果物フォルダではありません）。
- 起動する argv（シェルを通さず順に実行し、非 0 で止めます）: `git clone --depth 1 --no-checkout`、`git fetch --depth 1 origin <sha>`、`git checkout --detach FETCH_HEAD`、`cmake -S <dir> -B <dir>/build -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF`、`cmake --build <dir>/build --target llama-cli llama-tokenize llama-perplexity`。
- 進捗は EVENT 行（`name: llama_cpp_setup`、開始と終了ごと）で出します。`trainer.OPS` へ直接登録し、CLI から呼べます。
- 試験は `test_llama_cpp_setup.py`（plan は起動しない・確認なしは拒否・確認ありは argv を順に起動・失敗で停止・不正な要求の拒否）。実際の clone と build は試験で行いません。
