# チャットのトークン数を、成果物の tokenizer.json で数える（U555）。数えられない時は UTF-8 のバイト数の概算に戻す。
# {"責務":{"module":"成果物のトークナイザーで文字列のトークン数を数え、実測か概算かを返す"},
#  "処理":["tokenizer.json を読む","符号化して数える","失敗したらバイト数の概算にする"],"引数":[],"戻り値":[],"副作用":{"ファイル":"読むだけ"}}
import os

import hf_tokenizer
from trainer import InputError


# {"責務":{"count_tokens":"文字列のトークン数を数える"},
#  "引数":{"model_dir":"成果物のフォルダ（tokenizer.json を含む。None 可）","text":"数える文字列","tokenizer":"読み込み済みの HFTokenizer（省略可）"},
#  "戻り値":"{tokens: 数, token_source: 'tokenizer' か 'fallback'}。fallback は UTF-8 のバイト数の概算","副作用":"tokenizer.json を読む",
#  "エラー":"投げない（読めない・符号化できない時は fallback）","補足":"画面は token_source が tokenizer でない時に「概算」と表示する"}
def count_tokens(model_dir, text, tokenizer=None):
    tok = tokenizer
    if tok is None and model_dir:
        try:
            tok = hf_tokenizer.load(os.path.join(model_dir, "tokenizer.json"))
        except (InputError, OSError):
            tok = None
    if tok is not None:
        try:
            return {"tokens": len(tok.encode(text)), "token_source": "tokenizer"}
        except InputError:
            pass
    return {"tokens": len(text.encode("utf-8")), "token_source": "fallback"}
