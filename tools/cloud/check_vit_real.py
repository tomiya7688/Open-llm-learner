# 実際の事前学習済み ViT の重みで vit_features を動かし、形と値の要約を出す（U187）。
# {"責務":{"main":"環境変数 OPEN_LLM_VIT_DIR のフォルダの ViT で、小さな画像の特徴の形と要約を確かめる"},
#  "処理":["OPEN_LLM_VIT_DIR が無ければ『未実施』と出して終了コード 2 を返す","ある時は、縦横 32 の濃淡の画像で vit_features を呼ぶ","トークン数・次元・値の平均と最大の要約を出す"],
#  "引数":{},"戻り値":"終了コード（0 は確認済み、2 は未実施、1 は失敗）","副作用":"標準出力に要約を書く（フォルダは読むだけ）"}
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "core", "cmd", "mods", "train")
sys.path.insert(0, os.path.normpath(ROOT))


def main():
    folder = os.environ.get("OPEN_LLM_VIT_DIR", "")
    if not folder:
        print("未実施: OPEN_LLM_VIT_DIR が空です（事前学習済み ViT のフォルダを指定してください）")
        return 2
    import vit_encoder
    img = [[(r * 32 + c) % 256 for c in range(32)] for r in range(32)]
    try:
        out = vit_encoder.vit_features({"model_dir": folder, "pixels": img})
    except ValueError as exc:
        print(f"失敗: {exc}")
        return 1
    feats = out["features"]
    flat = [v for row in feats for v in row]
    print(json.dumps({"tokens": out["tokens"], "dim": out["dim"],
                      "mean": round(sum(flat) / len(flat), 6), "max_abs": round(max(abs(v) for v in flat), 6)},
                     ensure_ascii=False))
    ok = out["tokens"] > 1 and out["dim"] > 1 and all(map(lambda v: v == v, flat))
    print("確認済み" if ok else "失敗: 形または値が不正")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
