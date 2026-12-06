#!/usr/bin/env bash
# 学習環境のセットアップ。GPU があれば GPU 版の PyTorch を、無ければ CPU 版を入れる。
# 使い方: tools/setup_train_env.sh [--dry-run] [--force]
#   --dry-run  入れるものと実行するコマンドを表示するだけにする（何も入れない）
#   --force    PyTorch が既に入っていても、入れ直す
# 環境変数:
#   OLL_TORCH_GPU_INDEX  GPU 版の pip の index（既定は PyPI。CUDA 版の wheel を入れる）
#   OLL_TORCH_CPU_INDEX  CPU 版の pip の index（既定は https://download.pytorch.org/whl/cpu）
#   OLL_TORCH_ALLOW_DEFAULT=1  CPU 版の index に届かない時、既定の index（CUDA 版を含む）で代用する
set -euo pipefail

DRY_RUN=0
FORCE=0
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY_RUN=1 ;;
    --force) FORCE=1 ;;
    *) echo "不明な引数: $arg" >&2; exit 2 ;;
  esac
done

PY="${PYTHON:-python3}"
CPU_INDEX="${OLL_TORCH_CPU_INDEX:-https://download.pytorch.org/whl/cpu}"
GPU_INDEX="${OLL_TORCH_GPU_INDEX:-}"

# GPU を検出する。nvidia-smi が動き、GPU を一つ以上列挙できた時だけ GPU とみなす。
# {"責務":{"detect_gpu":"NVIDIA の GPU があるかを調べる"},"戻り値":{"status":"0 なら GPU あり、1 なら無し"}}
detect_gpu() {
  if command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi -L >/dev/null 2>&1 && [ -n "$(nvidia-smi -L 2>/dev/null)" ]; then
    return 0
  fi
  return 1
}

# 既に入っている PyTorch が使えるかを調べる（import できれば 0）。
# {"責務":{"torch_present":"torch を import できるかを調べる"},"戻り値":{"status":"0 なら使える"}}
torch_present() {
  "$PY" -c "import torch" >/dev/null 2>&1
}

if torch_present && [ "$FORCE" -eq 0 ]; then
  "$PY" -c "import torch; print('PyTorch は既に入っています:', torch.__version__, '/ CUDA:', torch.cuda.is_available())"
  echo "入れ直す場合は --force を付けてください。"
  exit 0
fi

if detect_gpu; then
  KIND="gpu"
  echo "GPU を検出しました。GPU 版の PyTorch を入れます。"
  if [ -n "$GPU_INDEX" ]; then
    CMD=("$PY" -m pip install --break-system-packages --upgrade torch --index-url "$GPU_INDEX")
  else
    CMD=("$PY" -m pip install --break-system-packages --upgrade torch)
  fi
else
  KIND="cpu"
  echo "GPU が見つかりません。CPU 版の PyTorch を入れます。"
  CMD=("$PY" -m pip install --break-system-packages --upgrade torch --index-url "$CPU_INDEX")
fi

echo "種類: $KIND"
echo "実行: ${CMD[*]}"
if [ "$DRY_RUN" -eq 1 ]; then
  echo "（--dry-run のため、実行しません）"
  exit 0
fi

if ! "${CMD[@]}"; then
  if [ "$KIND" = "cpu" ] && [ "${OLL_TORCH_ALLOW_DEFAULT:-0}" = "1" ]; then
    echo "CPU 版の index に届かないため、既定の index で入れ直します（CUDA 版の wheel を含み、容量が大きくなります）。"
    "$PY" -m pip install --break-system-packages --upgrade torch
  else
    echo "PyTorch の導入に失敗しました。CPU 版の index（$CPU_INDEX）に届くか確かめてください。" >&2
    echo "どうしても既定の index で入れる場合は、OLL_TORCH_ALLOW_DEFAULT=1 を付けて再実行してください。" >&2
    exit 1
  fi
fi

# 入ったものを確かめる。GPU 版を選んだのに CUDA が使えない時は、警告する。
"$PY" -c "import torch; print('入りました:', torch.__version__, '/ CUDA:', torch.cuda.is_available())"
if [ "$KIND" = "gpu" ] && ! "$PY" -c "import torch,sys; sys.exit(0 if torch.cuda.is_available() else 1)"; then
  echo "警告: GPU は見つかりましたが、PyTorch から CUDA が使えません。ドライバーと CUDA 版の対応を確かめてください。" >&2
  exit 3
fi
