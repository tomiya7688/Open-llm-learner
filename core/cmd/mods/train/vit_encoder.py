# CPU で動く事前学習済み画像エンコーダ（ViT）の特徴を返す。GPU は使わない（U184）。
# {"責務":{"module":"ローカルの ViT のフォルダを読み、画像の特徴（パッチごとのベクトル）を返す"},
#  "処理":["画像（濃淡 H×W または色 H×W×3、0〜255）を 0〜1 にし、ViT の入力の大きさに拡大・縮小する","ローカルのフォルダの ViT を CPU で一度だけ読む","特徴を (トークン数, 次元) の配列で返す"],
#  "引数":{"req":"model_dir（ローカルのフォルダ）・pixels（画像）"},
#  "戻り値":{"features":"トークンごとの特徴の配列","tokens":"トークン数","dim":"特徴の次元"},
#  "副作用":{"通信":"なし（読むのはローカルのフォルダだけ）","読込":"model_dir の config.json と重み"},
#  "エラー":"フォルダや画像の誤りは ValueError（INVALID_INPUT）"}
import os

import torch
import torch.nn.functional as F

MAX_PIXELS = 512 * 512  # 入力画像の画素数の上限（CPU の時間を抑える）
_CACHE = {}  # 読み込んだ ViT のキャッシュ（同じフォルダを二度読まない）


# {"責務":{"load_encoder":"ローカルのフォルダから ViT を読み、評価モードにする"},
#  "引数":{"model_dir":"config.json と重みのあるフォルダ"},"戻り値":{"model":"評価モードの ViT","size":"入力の一辺"},
#  "副作用":{"読込":"フォルダ"},"エラー":"フォルダが無い・読めない時は ValueError"}
def load_encoder(model_dir):
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir は空でない文字列にしてください")
    if not os.path.isdir(model_dir):
        raise ValueError("model_dir のフォルダが見つかりません")
    if model_dir in _CACHE:
        return _CACHE[model_dir]
    try:
        from transformers import ViTModel
        model = ViTModel.from_pretrained(model_dir, local_files_only=True)
    except Exception as exc:  # 読めない・形が違う時は利用者が直せる入力の誤り
        raise ValueError(f"ViT を読めません: {exc}") from exc
    model.eval()
    size = int(model.config.image_size)
    _CACHE[model_dir] = (model, size)
    return model, size


# {"責務":{"to_tensor":"画素の配列を、ViT の入力（1, 3, S, S）の浮動小数点に変える"},
#  "引数":{"pixels":"濃淡 H×W または色 H×W×3 の配列","size":"ViT の入力の一辺"},
#  "戻り値":{"x":"(1, 3, size, size) の 0〜1 の浮動小数点"},"副作用":{},"エラー":"形が合わない時は ValueError"}
def to_tensor(pixels, size):
    if not isinstance(pixels, list) or not pixels or not isinstance(pixels[0], list) or not pixels[0]:
        raise ValueError("pixels は同じ大きさの行の配列にしてください")
    h, w = len(pixels), len(pixels[0])
    if h * w > MAX_PIXELS:
        raise ValueError(f"画像の画素数は {MAX_PIXELS} 以下にしてください")
    if isinstance(pixels[0][0], list):
        if not all(isinstance(r, list) and len(r) == w and all(isinstance(px, list) and len(px) == 3 for px in r) for r in pixels):
            raise ValueError("色の画像は H×W×3（RGB）の配列にしてください")
        t = torch.tensor(pixels, dtype=torch.float32).permute(2, 0, 1)
    else:
        if not all(isinstance(r, list) and len(r) == w and all(not isinstance(px, list) for px in r) for r in pixels):
            raise ValueError("濃淡の画像は H×W の二次元配列にしてください（色の画像は H×W×3）")
        t = torch.tensor(pixels, dtype=torch.float32).unsqueeze(0).repeat(3, 1, 1)
    t = (t / 255.0).unsqueeze(0)
    return F.interpolate(t, size=(size, size), mode="bilinear", align_corners=False)


# {"責務":{"vit_features":"画像の特徴を、ローカルの ViT で CPU で求める（op: vit_features）"},
#  "処理":["model_dir の ViT を読む（キャッシュ）","画像を ViT の入力の大きさにする","最後の隠れ状態を返す"],
#  "引数":{"req":"model_dir・pixels"},
#  "戻り値":{"features":"トークンごとの特徴","tokens":"トークン数","dim":"次元"},
#  "副作用":{"読込":"model_dir"},"エラー":"入力の誤りは ValueError（INVALID_INPUT）"}
def vit_features(req):
    model, size = load_encoder(req.get("model_dir"))
    x = to_tensor(req.get("pixels"), size)
    with torch.no_grad():
        hidden = model(pixel_values=x).last_hidden_state[0]
    features = hidden.tolist()
    return {"features": features, "tokens": len(features), "dim": len(features[0])}
