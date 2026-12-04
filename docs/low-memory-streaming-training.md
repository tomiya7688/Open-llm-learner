# Low-memory model streaming: ストリーミング学習と品質保証

> 目的: Adapter・全パラメータ学習をストリーミングで行う方法、Project設定、準備済みArtifact、性能と品質の原則を定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 親: [Low-memory model streaming draft](low-memory-streaming-draft.md)

## Streamed adapter training

Low-memory training is a separate capability from inference.

For LoRA/adapter training:

- base weights remain frozen;
- frozen base layers are streamed one layer at a time;
- trainable adapters remain resident on the GPU/device;
- forward/backward scheduling must preserve what is required for gradients;
- only adapter parameters are optimized/saved.

This is suitable for an official low-VRAM LoRA path.

It is **not equivalent to native/full fine-tuning**.

## Native/full fine-tuning

Full fine-tuning changes the base weights and therefore needs a different write-back/checkpoint strategy.

Open LLM Learner should keep this as a separate implementation/research path.

Potential approaches include:

- layer-wise weight update and write-back;
- optimizer-state sharding/offload;
- activation checkpointing/offload;
- staged/layerwise fine-tuning;
- distributed or CPU/NVMe offload.

These must not be marketed as AirLLM-style streamed LoRA unless they actually implement equivalent semantics.

## Project configuration

Runtime/training config may record:

```json
{
  "memory": {
    "mode": "auto",
    "target_vram_bytes": null,
    "max_ram_bytes": null,
    "cache_dir": null,
    "prefetch": true,
    "delete_prepared_source": false
  }
}
```

Advanced implementation-specific fields remain under the selected MOD's config.

## Prepared artifacts

A Runtime may generate a prepared model representation:

```text
prepared-model/
├─ manifest.json
├─ layers/
│  └─ ...
├─ experts/
│  └─ ...
└─ metadata/
```

The exact layout is owned by the Runtime MOD and is referenced as an opaque Artifact by the Core.

Prepared artifacts should include enough source identity metadata to detect stale caches after the source model changes.

## Performance principle

Low VRAM is not automatically better.

Streaming can greatly reduce device memory while severely reducing tokens/second because of storage and transfer latency.

Therefore the UI should show separate estimates/measurements for:

- peak VRAM;
- peak RAM;
- disk requirement;
- preparation time;
- first-token latency;
- tokens/second.

The default `auto` strategy should prefer resident execution when the model comfortably fits.

## Quality guarantee

The reference project may test only hardware available to maintainers.

The architecture must permit very large models, but advertised working model/hardware combinations require measured validation.
