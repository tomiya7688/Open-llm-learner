# MOD Package v1

> 目的: MODの配布単位（mod.json を含むディレクトリ）と構成を定める。
> 状態: 基準仕様（baseline）
> 最終確認日: 2026-12-04

Status: **baseline specification**

A MOD package is a directory containing a `mod.json` manifest and everything needed to start the MOD.

## Directory layout

Recommended layout:

```text
example-mod/
├─ mod.json
├─ bin/
│  └─ ...
├─ schemas/
│  └─ ...
├─ scripts/
│  └─ ...
└─ assets/
   └─ ...
```

A distributable package should be self-contained for its target platform.

Official packages must not require a user-managed system Python installation.

## Manifest

Example:

```json
{
  "format":"open-llm-learner.mod",
  "format_version":1,
  "id":"official.file",
  "name":"Official File MOD",
  "version":"0.1.0",
  "protocol":"1.0",
  "entry":{
    "command":"bin/file-mod",
    "args":[]
  },
  "concurrency":"serial",
  "permissions":[
    "host.filesystem.read"
  ],
  "provides":{
    "read_text":{
      "capability":"filesystem.read_text",
      "input_schema":"schemas/read-text.input.schema.json",
      "output_schema":"schemas/read-text.output.schema.json"
    }
  },
  "dependencies":[]
}
```

## Required fields

- `format`: must be `open-llm-learner.mod`.
- `format_version`: package manifest format version.
- `id`: stable MOD identifier.
- `version`: semantic version string.
- `protocol`: required MOD protocol version.
- `entry.command`: executable path or a MOD URI.
- `provides`: actions exposed by the MOD.

## Entry command

A normal executable uses a package-relative path:

```json
{"command":"bin/my-mod","args":[]}
```

A Runner-backed script MOD may start through another installed MOD:

```json
{
  "command":"mod://official.runner.python",
  "args":["--script","scripts/main.py"]
}
```

The referenced Runner remains an ordinary MOD package. The script package declares it as a dependency.

The Core only resolves the `mod://` dependency to an installed package entrypoint; it does not need to understand Python, Luau, Ruby, or any other language.

## Actions

Each action may declare:

- a capability name;
- input JSON Schema;
- output JSON Schema;
- optional human-readable title/description.

Capability names are stable semantic identifiers. Multiple MODs may provide the same capability.

A project chooses which provider is bound to a capability.

## Concurrency

`concurrency` is one of:

- `serial`: one active invocation per MOD process;
- `parallel`: multiple active invocations may be sent concurrently.

Default: `serial`.

## Permissions

Permissions are strings declared by the MOD.

Initial reserved host permission namespace:

- `host.filesystem.read`
- `host.filesystem.write`
- `host.network`
- `host.process`
- `host.environment`

Additional permission namespaces may be introduced later.

A MOD may also require use of project capabilities through `dependencies` / project bindings.

The manifest declares requirements; the Core and project decide what is granted.

## Dependencies

Example:

```json
{
  "id":"official.runner.python",
  "version":">=0.1.0 <1.0.0"
}
```

v1 dependency resolution only needs to support installed package dependencies. A registry is not required for Core v0.1.

## Packaging rule

Official MODs and user MODs use the same manifest format and protocol.

There is no private official-only MOD interface.


## Discovery and resolution order

For a project that requests a MOD id/version, the Core resolves packages in this order:

1. project-local packages under `packages/mods/`;
2. the user's application-managed MOD installation directory;
3. official MODs bundled with the Open LLM Learner distribution.

The first exact compatible match is used.

Project-local packages intentionally have highest priority so a project can carry a pinned/private MOD without changing the global installation.

A project may record a package digest. If a digest is present, the resolved package must match it or the Core must report a reproducibility/integrity error rather than silently substituting another package.

## パッケージの要約（digest）

Project の `mods[].digest` に書いた値と、実際の MOD パッケージの内容が一致するかを確かめます。違えば、そのMODの権限を付与せず、起動を止めます（別のパッケージへの差し替えを検出するため）。

計算規則（`project.PackageDigest`）は次のとおりです。

1. パッケージのフォルダの中の、通常のファイルを全て集める（フォルダは数えない）。
2. 相対パスを `/` の区切りにし、その順に並べる。
3. 各ファイルについて「相対パス＋NUL（`\x00`）＋内容の sha256 の16進＋改行」の1行を作る。
4. 行を並べた順につなぎ、その sha256 の16進の前に `sha256:` を付けた文字列が要約です。

- シンボリックリンクや特殊ファイルを含むと、要約は作らず誤りにします（指す先が変わると要約が変わるため）。
- `digest` が `sha256:` で始まらない時は、対応していない算出方法として拒否します。
- `digest` が空の時は照合しません。
- 要約の値は `oll mod-digest <MODパッケージのフォルダ>` で表示できます。表示された値を `project.json` の `mods[].digest` に書きます。
- 照合は、MOD を付与する時（`ApplyGrants`）に行います。試験は `project/digest_test.go`（同じ内容で一致、内容・名前の変更で不一致、シンボリックリンクの拒否、照合の規則、内容を変えたMODの拒否）と `cli/mod_digest_test.go`（表示の値で照合が通ること）です。
