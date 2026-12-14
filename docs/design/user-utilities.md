# 文章の補助機能（単位換算・和暦・表記の統一）の設計

> 目的: 利用者の文章づくりを助ける、外部へ送らない純粋な変換機能を、Python の部品として用意する。
> 状態: 設計済み（実装は作業表の U1901〜U1903）
> 最終確認日: 2026-12-14

## 要約

- 利用者の多くが、単位・元号・表記の確認を手で行っている（P401〜P500 の足りない要素から、件数の多いもの）。
- 三つとも、入力の文字列だけで決まる純粋な変換で、通信・外部サービス・学習を要しない。
- 実装は `core/cmd/mods/train/` の三つの部品と試験に限る。画面（チャット）と要求の配線は、次の単位で行う。

## 判断（設計者として決めたこと）

- 単位換算: 長さ・質量・体積・温度・面積の基本単位への換算表を持つ。換算できない組み合わせ（長さと質量など）はエラーにする。温度は加算を伴うため、係数ではなく関数で扱う。
- 和暦: 明治（1868 年 10 月 23 日）から令和までを、元号の開始日の表で扱う。元号の開始日より前の西暦は和暦に変換しない。西暦から元号への変換は、開始日以降で最も新しい元号を選ぶ。
- 表記の統一: 禁止語と推奨語の対の表を受け取り、本文の中の禁止語を見つける。自動置換はしない（見つけて一覧で返す）。大文字小文字は区別しない。
- 外部への送信・保存はしない。利用者の文章は、関数の引数と戻り値の中だけで扱う。

## U1901 単位換算（`core/cmd/mods/train/unit_convert.py`）

- 関数 `convert(value, src, dst) -> float`。対応: 長さ（m, cm, mm, km, inch, ft, yd, mile）、質量（g, kg, lb, oz）、体積（ml, l, cup, tsp, tbsp）、面積（m2, ha, tatami, sqft）、温度（C, F, K）。
- 異なる種類の単位の換算は ValueError。未知の単位は ValueError。値が有限の数でない場合は ValueError。
- 試験: 基準の換算（1 inch = 2.54 cm）、温度（0 C = 32 F = 273.15 K）、不一致の拒否、未知の単位の拒否、NaN の拒否、往復の誤差（1e-9 以内）。

## U1902 和暦・元号の変換（`core/cmd/mods/train/wareki.py`）

- 関数 `to_wareki(year, month, day) -> str`（例: 2026-12-14 → 令和8年12月14日）。`from_wareki(era, year, month, day) -> (y, m, d)`。
- 元号の表: 明治（1868-10-23）、大正（1912-07-30）、昭和（1926-12-25）、平成（1989-01-08）、令和（2019-05-01）。
- 元年は「元年」と書く。1868-10-23 より前、および未来の日付は ValueError。月日の不正（2 月 30 日など）は ValueError。
- 試験: 各元号の初日と最終日、元年の表記、元号の切り替わりの前日と当日、閏年を含む日付、不正な日付の拒否、from と to の往復。

## U1903 表記の統一（禁止語の検査）（`core/cmd/mods/train/term_check.py`）

- 関数 `find_terms(text, pairs) -> list`。pairs は `[{"ban": "...", "prefer": "..."}]`。戻り値は見つかった位置（開始・終了の文字位置）、禁止語、推奨語の一覧。
- 入力の検査: text は文字列、pairs は空でないリスト、各要素は ban と prefer が空でない文字列。違反は ValueError。
- 大文字小文字の区別はしない。禁止語が推奨語を含む場合（例: 「ら抜き」の検査）は、重なる範囲を両方とも返す。
- 試験: 一致の位置、大文字小文字、重なり、空の text、不正な pairs の拒否、一致が無い時の空の一覧。

## U1910 チャット画面への補助機能の配線

- チャット画面の入力欄の下に「補助」の欄を置く。単位換算・和暦・伏せ字・表記の検査の四つを、入力した文字列に対して実行し、結果を textContent で表示する。
- 既定の対の表は空。表記の検査は、利用者が自分の禁止語と推奨語を一行ずつ入れた時だけ動く。
- 試験: 純粋な組み立ての関数（入力の解析と結果の整形）を、既存のチャット試験の読込みで確かめる。実機の画面の確認は行わない（報告に未確認と書く）。

## U1911 補助機能の要求（op）への配線

- Python の部品（U1901〜U1909）を、学習の要求の任意の op として呼べるようにする。op の名前は utility_unit、utility_wareki、utility_terms、utility_redact、utility_diff、utility_exif、utility_timeline、utility_geojson、utility_stl。
- 入力は引数の辞書、出力は結果の辞書。学習と無関係なので、学習の状態や資源には触れない。
- serve_main.py の許可一覧に上記の op を足す。試験で一覧の件数と、未知の op の拒否を確かめる。

## 範囲外

- 表記の統一の対の表の既定値（利用者が編集する）。

## U1904 個人情報の伏せ字（`core/cmd/mods/train/redact.py`）

- 関数 `find_personal(text) -> list`（電話番号・メールアドレス・郵便番号の位置と種類）、`mask(text) -> (masked, count)`（見つかった箇所を「＊」で置き換える）。
- 外部へ送らない。入力は文字列のみ。
- 試験: 電話（固定・携帯）、メール、郵便番号（〒の有無）、一致しない数字列（年号や金額）が伏せられないこと、件数、空の text。

## U1905 文書の比較（差分の表示）（`core/cmd/mods/train/doc_diff.py`）

- 関数 `diff_lines(old, new) -> list`。戻り値は行の種類（同じ・追加・削除）と本文の列。標準ライブラリの difflib を使う。
- 試験: 同一の文書（全行が同じ）、追加だけ、削除だけ、空の文書、改行コードの違い（CRLF と LF を同じ行として扱う）。

## U1906 写真の位置情報（EXIF）の削除（`core/cmd/mods/train/exif_strip.py`）

- 関数 `strip_gps(jpeg_bytes) -> bytes`。JPEG の APP1 セグメントのうち、Exif の GPS の情報を含むものを取り除く。JPEG でない入力は ValueError。
- 試験: GPS を含む最小の JPEG（テスト内で組み立てる）から位置情報が消えること、JPEG 以外の拒否、途中で切れたデータの拒否。

## U1907 年表（日付の抽出と並べ替え）（`core/cmd/mods/train/timeline.py`）

- 関数 `extract_dates(text) -> list`（西暦の年月日を出現順に取り出す）、`sort_events(events) -> list`（日付の昇順、同じ日付は出現順を保つ）。
- 試験: 西暦の表記（2026年12月14日、2026/12/14）の抽出、年だけの抽出、同日の出現順、不正な日付の除外（2 月 30 日）。

## U1908 地図データ（GeoJSON）の要約（`core/cmd/mods/train/geojson_summary.py`）

- 関数 `summarize(text) -> dict`。種類（Point・LineString・Polygon など）の件数、全体の範囲（最小・最大の経度と緯度）、プロパティの名前の一覧を返す。JSON でない・GeoJSON の形でない入力は ValueError。
- 試験: 点・線・面の件数、範囲の計算、プロパティ名、JSON でない入力の拒否、FeatureCollection 以外の形の拒否。

## U1909 三次元図面（STL）の要約（`core/cmd/mods/train/stl_summary.py`）

- 関数 `summarize_ascii(text) -> dict`。三角形の数と、座標の範囲（最小・最大の x・y・z）を返す。ASCII の STL のみ対象。バイナリは ValueError。
- 試験: 三角形の数、範囲、空の入力の拒否、バイナリ判定の拒否（先頭が solid でない時）。

## U1912 文字コード（Shift_JIS・CP932）の取り込み（`core/cmd/mods/train/text_decode.py`）

- 関数 `decode_text(data: bytes) -> (text, encoding)`。UTF-8（BOM の有無を含む）を先に試し、だめなら CP932 を試す。どちらでもなければ ValueError。
- 利用者の古い文書（Shift_JIS の .txt）を取り込めるようにするための部品。既存の読込み（trainer.read_dataset_bytes）への接続は次の単位。
- 試験: UTF-8、UTF-8 BOM、CP932 の日本語、空のデータ、どちらでもないバイト列の拒否。

## U1913 音声（WAV）のヘッダの要約（`core/cmd/mods/train/wav_summary.py`）

- 関数 `summarize_wav(data: bytes) -> dict`。チャンネル数、サンプリング周波数、ビット深度、長さ（秒）を返す。RIFF/WAVE でない入力は ValueError。
- mp3 などは対象外（ValueError）。音声の内容は読まない。
- 試験: 最小の WAV（テスト内で組み立て）の要約、長さの計算、RIFF でない入力の拒否、途中で切れたデータの拒否。

## U1914 表からの棒グラフ（SVG）（`core/cmd/mods/train/chart_svg.py`）

- 関数 `bar_chart_svg(labels, values, title) -> str`。表の一列（ラベル）と一列（数値）から、SVG の文字列を返す。外部のライブラリは使わない。
- 値は有限の数だけ。ラベルは文字列。件数が 0 や長さが違う入力は ValueError。タイトルと文字は XML エスケープする。
- 試験: 基本の描画（要素の数）、タイトルのエスケープ（&lt; などが残る）、長さ違いの拒否、NaN の拒否、空の入力の拒否。

## U1915 小テストの作成（穴埋め）（`core/cmd/mods/train/quiz_gen.py`）

- 関数 `make_blanks(sentences, seed, count) -> list`。文から語を選び、穴埋めの問題（問題文・答え）を作る。seed を固定すると同じ結果になる。
- 語は、文の中の空白で区切った語のうち、二文字以上の語から選ぶ。count を超える問題は作らない。文が無ければ空の一覧。
- 試験: 同じ seed で同じ結果、count の上限、答えが問題文の空欄に一致、空の入力、二文字未満しか無い文。

## U1916 手順の一歩ずつの表示（`core/cmd/mods/train/steps.py`）

- 関数 `split_steps(text) -> list`。番号付きの行（1. 2. や 1) など）と、空行で区切られた段落を、一歩ずつの一覧にする。
- 戻り値は {no, text} の一覧。番号が無い入力は段落ごとに一歩にする。空の入力は空の一覧。
- 試験: 番号付き、段落、番号の飛び、空の入力。

## U1917 文章の読み上げ（ブラウザの音声合成）（`gui/chat/app.js` と `gui/chat/index.html`）

- チャットの各回答に「読み上げ」ボタンを置く。ブラウザの speechSynthesis を使い、サーバーへは送らない。対応しない環境ではボタンを隠す。
- 停止ボタンを置く。読み上げ中に別の回答を読むと、前の読み上げを止める。
- 試験: 読み上げの判定の純粋関数（対応しているか・読む文を整える）を node --test で確かめる。実際の音声は確かめない（報告に未確認と書く）。

## U1918 電卓（安全な式の計算）（`core/cmd/mods/train/calc_safe.py`）

- 関数 `evaluate(expr) -> float`。四則演算（+ - * /）、括弧、べき乗（**）、小数点、符号だけを扱う。名前・関数呼び出し・属性は受け付けない（eval を使わない）。
- 空の式、未対応の文字、括弧の不一致、0 での割り算、有限でない結果は ValueError。文字列以外は TypeError。
- 試験: 優先順位と括弧、べき乗、小数、符号、0 での割り算の拒否、未対応の文字（import や名前）の拒否、空の式、長すぎる式（500 文字超）の拒否。

## U1919 会話の書き出し（Markdown）（`core/cmd/mods/train/chat_export.py`）

- 関数 `to_markdown(messages, title) -> str`。messages は {role, text} の一覧。役割ごとに見出しを付け、本文はそのまま入れる。
- role は user・assistant のみ。それ以外は ValueError。タイトルは改行を含まない文字列にする（改行は空白に置き換える）。
- 試験: 基本の書き出し、役割の見出し、未知の役割の拒否、タイトルの改行の除去、空の一覧、文字列以外の拒否。
