# Low-memory model streaming: 実行時のストリーミング方式

> 目的: Runtimeモードと、層・Expert単位のストリーミング、先読み、常駐する部品の扱いを定める。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 親: [Low-memory model streaming draft](low-memory-streaming-draft.md)

## Runtime modes

A Runtime MOD may expose:

```json
{
  "memory_mode": "auto"
}
```

Initial values:

- `auto`
- `resident`
- `layer_stream`
- `expert_stream`
- `cpu_offload`

The Core does not interpret these modes. They belong to the Runtime MOD configuration.

### auto

The Runtime performs a preflight using:

- model/checkpoint size;
- free VRAM;
- free system RAM;
- disk availability;
- model architecture support;
- quantization/storage format;
- requested sequence length / runtime settings.

It then selects the least expensive mode that fits.

The preferred order is generally:

1. resident/full load when practical;
2. partial/offload mode;
3. layer streaming;
4. expert streaming for supported sparse MoE models.

Exact policy belongs to the Runtime MOD.

## Dense layer streaming

For a dense/sequential model:

1. split or index checkpoint weights by executable layer;
2. keep the current layer's weights on the execution device;
3. run the layer;
4. evict weights that are no longer needed;
5. load the next layer;
6. optionally prefetch the next layer while the current one computes.

Large checkpoints should remain on disk or mapped host storage rather than being materialized in full RAM/VRAM.

The implementation may cache prepared layer shards for later runs.

## Sparse MoE expert streaming

Where the model architecture permits independent expert loading:

1. keep non-expert/resident components available as required;
2. determine which experts are selected by routing;
3. load only selected experts;
4. execute them;
5. evict/reuse expert slots;
6. cache/prefetch likely or upcoming experts when useful.

This is preferable to loading an entire MoE layer when only a small subset of experts is active.

The Runtime must fall back to layer streaming or another safe strategy if the architecture/checkpoint format cannot support expert-level access.

## Prefetch and double buffering

Streaming is usually I/O-bound.

A Runtime may overlap:

- disk -> host loading;
- host -> device transfer;
- current-layer/expert compute.

The implementation should make prefetch optional because the ideal depth depends on storage, RAM, PCIe/device bandwidth, and model structure.

## Resident components

Some modules may need or benefit from remaining resident:

- embeddings;
- output heads;
- routers;
- small normalization/config state;
- adapters;
- vision/text towers where applicable;
- KV cache and other runtime state.

The exact resident set is Runtime-specific.
