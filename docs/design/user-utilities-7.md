# 利用者の補助機能（第七陣）

> 目的: 一般の利用者が手元で長い文章と学習データを整えるための純粋な関数をまとめる。外部への通信はしない。各関数は core/cmd/mods/train/ に置き、画面からは学習画面の補助機能の節か op から呼べるようにする。
> 状態: 設計中
> 最終確認日: 2026-12-15

## U3201 長文の分割（文の境界で区切り、前後を一部重ねる）

- 入力: 文字列 text、1 区間の最大字数 max_chars（1 以上の int、bool 不可）、重ねる字数 overlap（0 以上で max_chars 未満の int、bool 不可）。
- 処理: 句点（。！？!?．.）と改行を文の境界とし、境界の文字は直前の文に含める。文を順に本体へ足し、重ねを除いた本体と重ねの合計が max_chars 以下に収まるように区間を作る。文が1区間に収まらない時は、max_chars（重ねを除いた字数）で強制的に切る。次の区間の先頭には、前の区間の末尾 overlap 字を重ねる。空白だけの区間は返さない。字数は str の長さ（文字数）で数える。
- 出力: 区間の列（list of str）。空文字列や空白だけの文字列なら空の列。
- 拒否（ValueError）: text が str でない、max_chars が 1 未満または int でない、overlap が 0 未満または max_chars 以上、または int でない（bool を含む）。
- 補足: 各区間の長さは必ず max_chars 以下になる。overlap が 0 で空白を含まない文章なら、区間を連結すると元の文章に戻る。

## U3202 学習データの JSONL 検査（行ごとの必須キーと文字数）

- 入力: JSONL の文字列 text（1 行に 1 つの JSON オブジェクト）、必須キーの列 required_keys（文字列の列）、値の文字数の上限 max_chars（1 以上の int、bool 不可）。
- 処理: 改行で行に分け、行番号を 1 から付ける。空行（空白だけの行を含む）は数えない。各行を JSON として読み、次を順に確かめる: 読めること、オブジェクトであること、各必須キーがあること、その値が文字列であること、その値の文字数が max_chars 以下であること。問題がなければ正しい行数を 1 増やし、問題があれば最初に見つけた 1 件の理由を問題の一覧に足す。
- 出力: {"ok_lines": 正しい行数, "problems": [{"line": 行番号（1 始まり）, "reason": 理由}]}。ok_lines と problems の件数を足すと、空行を除いた行数になる。
- 拒否（ValueError）: text が str でない、required_keys が文字列の列（list か tuple）でない、max_chars が 1 未満の int でない（bool を含む）。
- 補足: 理由は「JSON として読めない」「JSON オブジェクトでない」「必須キーがない: キー名」「値が文字列でない: キー名」「文字数が上限を超える: キー名」のいずれか。

## U3203 学習済みモデルの説明文

- 入力: 学習の設定 config（dict）と評価結果 metrics（dict）。config の使うキーは name（必須、空でない str）、base・method・data_note（任意、str）。metrics のキーは str、値は int か float（bool は不可）。
- 処理: config と metrics を先に確かめる。Markdown を次の順で作る。先頭は「# name」（name は前後の空白を除く）。「## 概要」には base を「- ベース: 値」、method を「- 学習の方法: 値」の一行で出す。無いキー（空白だけを含む）の行は出さない。「## 評価」には metrics の各行を「- キー: 値」で、キーの昇順に並べる。値は float なら小数第四位まで（例: 0.5 は 0.5000）、int はそのまま出す。「## データ」には data_note を本文として出す。無ければ本文は空にする。「## 注意」には次の文を固定で入れる。「この説明文は学習の設定と評価から自動で作られています。利用の前に確かめてください。」 config の他のキーは無視する。
- 出力: Markdown の文字列（str）。末尾は改行 1 つ。見出しの節（概要・評価・データ・注意）は中身が無くても出す。
- 拒否（ValueError）: config が dict でない。name が無い、空、または str でない。metrics が dict でない。metrics のキーが str でない。metrics の値が数でない（bool を含む）。metrics の値が NaN または無限大。
- 補足: base・method・data_note の値が str でない時は、無いものとして扱う（拒否はしない）。説明文には config の他のキー（個人情報になりうる値を含む）を出さない。実装は core/cmd/mods/train/model_card.py、試験は test_model_card.py。

## U3204 学習の損失の傾き

- 入力: 損失の列 losses（数の list か tuple。bool は不可、NaN と無限大は不可）、平均の幅 window（1 以上の int、bool 不可）、止まったとみなす相対的な変化の上限 flat_ratio（0 より大きい有限の数、bool 不可）。
- 処理: 三つの入力を先に確かめる。列の長さが window * 2 未満なら、判定は「データ不足」、recent_mean と slope は 0.0 とする。そうでなければ、末尾の window 個の平均を recent_mean、その前の window 個の平均を prev_mean とする。slope は (recent_mean - prev_mean) / window とする。相対変化 |recent_mean - prev_mean| / max(|prev_mean|, 1e-12) が flat_ratio 以下なら「止まった」とする（ちょうど flat_ratio の時を含む）。それ以外で recent_mean が prev_mean より小さければ「下がっている」、そうでなければ「上がっている」とする。
- 出力: {"verdict": 判定の文字列（「下がっている」「止まった」「上がっている」「データ不足」のいずれか）, "recent_mean": 直近の平均（float）, "slope": 傾き（float）}。
- 拒否（ValueError）: losses が list か tuple でない。losses の要素が数でない（bool を含む）。losses の要素が NaN または無限大。window が int でない（bool を含む）か、1 未満。flat_ratio が数でない（bool を含む）、NaN・無限大、または 0 以下。
- 補足: 判定に使うのは末尾の 2 区間だけで、それより前の値は影響しない。実装は core/cmd/mods/train/loss_trend.py、試験は test_loss_trend.py。
