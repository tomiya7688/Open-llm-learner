# 用途特化のプリセットと学習規則のプリセット（U206・U207）。Recipe の仕組み（recipe.settings）で、学習の設定を一式渡せるようにする。
# {"責務":{"module":"用途ごとの設定と学習規則の名前付きの組を持ち、学習の入力（recipe）として渡せる形にする"},
#  "処理":["プリセットの一覧を返す（preset_list）","選んだプリセットと規則を、学習の recipe 形式にまとめる（preset_apply）","trainer.settings で必ず検査する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
# {"責務":{"PRESETS":"用途ごとのプリセット（id・説明・設定）の一覧"},
#  "フィールド":{"id":"名前（空でない）","purpose":"用途の説明","settings":"学習設定（trainer.DEFAULTS のキーだけ）"}}
PRESETS = (
    {"id": "chat-tiny", "purpose": "短い会話の返答を作る小さな Transformer",
     "settings": {"arch": "transformer", "d_model": 128, "n_layer": 2, "n_head": 4, "context": 128, "steps": 2000}},
    {"id": "classify-short", "purpose": "短い文の分類（判断 Task の土台）",
     "settings": {"arch": "gru", "d_model": 64, "n_layer": 1, "context": 64, "steps": 800}},
    {"id": "name-generator", "purpose": "名前や短い語の生成（1 行ずつの学習）",
     "settings": {"arch": "lstm", "d_model": 96, "n_layer": 1, "context": 32, "steps": 1500}},
    {"id": "code-tiny", "purpose": "短い記号の列（コードの断片）の生成",
     "settings": {"arch": "transformer", "d_model": 128, "n_layer": 3, "n_head": 4, "context": 256, "steps": 3000,
                  "vocab_merges": 300}},
    # モデルの大きさの目安（U342）。size-small は数十万パラメータで速く試す、size-large は docs で測った約 2561 万パラメータ（d_model 512・8 層・文脈 256）
    {"id": "size-small", "purpose": "数十万パラメータの小さな Transformer（速く試す）",
     "settings": {"arch": "transformer", "d_model": 96, "n_layer": 3, "n_head": 4, "context": 64, "steps": 800}},
    # 中規模（U534）。size-small と size-large の間（d_model 256・6 層・文脈 128）
    {"id": "size-medium", "purpose": "数百万パラメータの中規模 Transformer（small と large の間）",
     "settings": {"arch": "transformer", "d_model": 256, "n_layer": 6, "n_head": 8, "context": 128, "steps": 2000,
                  "batch_size": 16}},
    {"id": "size-large", "purpose": "約 2500 万パラメータの Transformer（測定済みの大きさ）",
     "settings": {"arch": "transformer", "d_model": 512, "n_layer": 8, "n_head": 8, "context": 256, "steps": 3000,
                  "batch_size": 16}},
    # 用途の追加（U456）。character は口調、calc は数式の文字列、lora-base は LoRA の補正が効きやすい土台
    {"id": "character", "purpose": "口調（キャラクターの話し方）を学習する小さな Transformer",
     "settings": {"arch": "transformer", "d_model": 96, "n_layer": 2, "n_head": 4, "context": 96, "steps": 1500}},
    # 話し方の用途（U2002）。回答の指示文は SYSTEM_TEXTS に置く。settings は character と同じ小さな Transformer の学習設定
    {"id": "easy-japanese", "purpose": "やさしい日本語で答える小さな Transformer（短い文・むずかしい語を避ける）",
     "settings": {"arch": "transformer", "d_model": 96, "n_layer": 2, "n_head": 4, "context": 96, "steps": 1500}},
    {"id": "polite-japanese", "purpose": "丁寧語（です・ます調）で答える小さな Transformer",
     "settings": {"arch": "transformer", "d_model": 96, "n_layer": 2, "n_head": 4, "context": 96, "steps": 1500}},
    {"id": "calc", "purpose": "四則演算の式（例: 12+34=46）を覚える短い文脈の Transformer（バイト語彙）",
     "settings": {"arch": "transformer", "d_model": 64, "n_layer": 2, "n_head": 4, "context": 24, "steps": 3000,
                  "vocab_merges": 0}},
    {"id": "lora-base", "purpose": "LoRA の補正が効きやすい小さな汎用の土台（LoRA は全層の全結合に当てる。土台の学習では lora_rank を 0 に上書きする）",
     "settings": {"arch": "transformer", "d_model": 64, "n_layer": 2, "n_head": 4, "context": 64, "steps": 600,
                  "lora_rank": 4, "lora_target": "all"}},
    # 系列→系列（U652）。translate は翻訳、proofread は文章校正、annotate は補足説明の既定。seq2seq の d_model・n_head・n_layer・batch_size の範囲に合わせる。
    # 文脈の長さは trainer の名前 context で書く（seq2seq の max_len は定数 MAX_LEN のため、プリセットの設定名にはしない）
    {"id": "translate", "purpose": "翻訳（入力文→出力文の系列→系列）の既定の設定",
     "settings": {"arch": "transformer", "d_model": 128, "n_layer": 2, "n_head": 4, "context": 128, "steps": 2000,
                  "batch_size": 16}},
    {"id": "proofread", "purpose": "文章校正（誤りを直した文を出す系列→系列）の既定の設定",
     "settings": {"arch": "transformer", "d_model": 96, "n_layer": 2, "n_head": 4, "context": 128, "steps": 1500,
                  "batch_size": 16}},
    {"id": "annotate", "purpose": "補足説明（文に説明を足す系列→系列）の既定の設定",
     "settings": {"arch": "transformer", "d_model": 128, "n_layer": 3, "n_head": 4, "context": 128, "steps": 2000,
                  "batch_size": 16}},
    # 用途の追加（U714）。翻訳・校正・補足は seq2seq の範囲（d_model 8〜256・n_layer 1〜4）で、試す（-fast）・既定・慎重（-careful）の三段にする。
    # 検索（search-*）と判断（judgment-*）は同じ三段で、土台の学習の steps が fast < 中 < careful になる。名前の頭の語が用途の分類
    {"id": "translate-fast", "purpose": "翻訳を速く試す（小さい系列→系列）",
     "settings": {"arch": "transformer", "d_model": 64, "n_layer": 1, "n_head": 4, "context": 96, "steps": 600,
                  "batch_size": 8}},
    {"id": "translate-careful", "purpose": "翻訳を慎重に学ぶ（大きめの系列→系列・長い学習）",
     "settings": {"arch": "transformer", "d_model": 192, "n_layer": 3, "n_head": 4, "context": 192, "steps": 4000,
                  "batch_size": 16}},
    {"id": "proofread-fast", "purpose": "校正を速く試す（小さい系列→系列）",
     "settings": {"arch": "transformer", "d_model": 64, "n_layer": 1, "n_head": 4, "context": 96, "steps": 500,
                  "batch_size": 8}},
    {"id": "proofread-careful", "purpose": "校正を慎重に学ぶ（大きめの系列→系列・長い学習）",
     "settings": {"arch": "transformer", "d_model": 160, "n_layer": 3, "n_head": 4, "context": 192, "steps": 3500,
                  "batch_size": 16}},
    {"id": "annotate-fast", "purpose": "補足説明を速く試す（小さい系列→系列）",
     "settings": {"arch": "transformer", "d_model": 64, "n_layer": 1, "n_head": 4, "context": 96, "steps": 600,
                  "batch_size": 8}},
    {"id": "annotate-careful", "purpose": "補足説明を慎重に学ぶ（大きめの系列→系列・長い学習）",
     "settings": {"arch": "transformer", "d_model": 192, "n_layer": 4, "n_head": 4, "context": 192, "steps": 4000,
                  "batch_size": 16}},
    # 設計書の Preset 例（presets-and-templates.md 2 節）の三つ。Local Code Edit は系列→系列、Game Help は意図の判断に近い小さな LSTM、Local Coding LLM は LoRA 付きのコード向けの土台。
    {"id": "code-edit", "purpose": "コードの構造的な編集（誤りを直した断片を出す系列→系列）の既定の設定。文脈は短く、決まった書き換えを学ぶ",
     "settings": {"arch": "transformer", "d_model": 128, "n_layer": 2, "n_head": 4, "context": 128, "steps": 2000,
                  "batch_size": 16, "vocab_merges": 300}},
    {"id": "game-help", "purpose": "ゲームの案内（意図の判断と候補の順位付け）を速く試す小さな LSTM",
     "settings": {"arch": "lstm", "d_model": 64, "n_layer": 1, "context": 48, "steps": 800,
                  "batch_size": 16}},
    {"id": "coding-lora", "purpose": "コード向けの土台に LoRA を当てる（全結合に当てる。学習は補正だけを更新し、土台を変えない）",
     "settings": {"arch": "transformer", "d_model": 128, "n_layer": 3, "n_head": 4, "context": 256, "steps": 1500,
                  "vocab_merges": 300, "lora_rank": 8, "lora_target": "all"}},
    {"id": "search-fast", "purpose": "検索（質問と候補の対応）を速く試す小さな LSTM",
     "settings": {"arch": "lstm", "d_model": 64, "n_layer": 1, "context": 64, "steps": 500,
                  "batch_size": 16}},
    {"id": "search-standard", "purpose": "検索（質問と候補の対応）の標準の Transformer",
     "settings": {"arch": "transformer", "d_model": 96, "n_layer": 2, "n_head": 4, "context": 96, "steps": 1500,
                  "batch_size": 16}},
    {"id": "search-careful", "purpose": "検索（質問と候補の対応）を慎重に学ぶ Transformer",
     "settings": {"arch": "transformer", "d_model": 160, "n_layer": 3, "n_head": 4, "context": 128, "steps": 3500,
                  "batch_size": 16}},
    {"id": "judgment-fast", "purpose": "文章の判断を速く試す小さな GRU",
     "settings": {"arch": "gru", "d_model": 48, "n_layer": 1, "context": 48, "steps": 500,
                  "batch_size": 16}},
    {"id": "judgment-standard", "purpose": "文章の判断の標準の Transformer",
     "settings": {"arch": "transformer", "d_model": 64, "n_layer": 2, "n_head": 4, "context": 64, "steps": 1200,
                  "batch_size": 16}},
    {"id": "judgment-careful", "purpose": "文章の判断を慎重に学ぶ Transformer",
     "settings": {"arch": "transformer", "d_model": 128, "n_layer": 3, "n_head": 4, "context": 96, "steps": 3000,
                  "batch_size": 16}},
)

# {"責務":{"SYSTEM_TEXTS":"話し方のプリセット（U2002）の回答の指示文（system）。キーはプリセットの id。指示文を持たないプリセットは含めない"}}
SYSTEM_TEXTS = {
    "easy-japanese": "むずかしい漢字や言葉を避け、短い文で、やさしい日本語で答えてください。",
    "polite-japanese": "丁寧語（です・ます調）で答えてください。相手に敬意を示し、丁寧な言い回しを使ってください。",
}

# {"責務":{"RULES":"学習規則（最適化の手法・学習率・反復数）の名前付きの組。プリセットと組み合わせて使う"},
#  "フィールド":{"id":"名前","purpose":"説明","settings":"学習設定（method・lr・steps・batch_size のみ）"}}
RULES = (
    {"id": "rule-quick", "purpose": "試しに動かす（短い学習・大きめの学習率）",
     "settings": {"method": "adamw", "lr": 5e-3, "steps": 200, "batch_size": 16}},
    {"id": "rule-standard", "purpose": "標準（AdamW・中くらいの学習率）",
     "settings": {"method": "adamw", "lr": 3e-3, "steps": 1000, "batch_size": 32}},
    {"id": "rule-careful", "purpose": "慎重（小さい学習率・長い学習）",
     "settings": {"method": "adamw", "lr": 1e-3, "steps": 3000, "batch_size": 32}},
)


# {"責務":{"preset_list":"プリセットと学習規則の一覧を返す（op: preset_list）。規則の各項目には、規則の意味を一文にした description を足す（U1405）"},
#  "処理":["規則を複製し、learn_rule_text の一文を description として足す","learn_rule_text に無い規則は description を空の文字列にする"],
#  "引数":{"req":"空の辞書でよい"},"戻り値":{"presets":"用途の一覧","rules":"規則の一覧（id・purpose・settings・description）"}}
def preset_list(req=None):
    import learn_rule_text  # 規則の説明文（U1405）。使う時に読む
    rules = []
    for r in RULES:
        item = dict(r)
        try:
            item["description"] = learn_rule_text.learn_rule_description(r["id"])
        except ValueError:
            # 説明の無い規則は、既存の項目を変えず、空の説明にする
            item["description"] = ""
        rules.append(item)
    return {"presets": [dict(p) for p in PRESETS], "rules": rules}


# {"責務":{"_find":"名前からプリセットか規則を探す"},"引数":{"table":"一覧","name":"名前"},"戻り値":"項目の辞書","エラー":"無い名前は InputError"}
def _find(table, name):
    import trainer  # 循環の読込みを避けるため、使う時に読む
    for item in table:
        if item["id"] == name:
            return item
    raise trainer.InputError(f"未知の名前です: {name}")


# {"責務":{"preset_apply":"用途プリセットと学習規則から、学習の recipe を作る（op: preset_apply）。利用者の値は後から上書きできる"},
#  "処理":["プリセットと規則を探す","設定を合わせ、trainer.settings で検査する","recipe 形式（id と settings）で返す"],
#  "引数":{"req":"preset（必須）・rule（省略時 rule-standard）・overrides（省略可、学習設定の辞書）"},
#  "戻り値":{"recipe":"学習の入力に渡せる recipe"},"エラー":"未知の名前・未知のキー・範囲外の値は InputError"}
def preset_apply(req):
    import trainer  # 循環の読込みを避けるため、使う時に読む
    preset = _find(PRESETS, req.get("preset"))
    rule = _find(RULES, req.get("rule", "rule-standard"))
    overrides = req.get("overrides", {})
    if not isinstance(overrides, dict):
        raise trainer.InputError("overrides は辞書にしてください")
    settings = {**preset["settings"], **rule["settings"], **overrides}
    recipe_id = f'{preset["id"]}+{rule["id"]}'
    cfg_req = {"recipe": {"id": recipe_id, "settings": settings}}
    trainer.settings(cfg_req)  # 範囲外・未知のキーは、ここで InputError になる
    return {"recipe": {"id": recipe_id, "settings": settings}}
