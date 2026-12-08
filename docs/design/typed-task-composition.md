# Typed Task Composition
> 目的: 「〇〇し、〇〇する」の Step を、型の検証できる Composition として扱う設計書。各 Task が named ports を持つ。
> 状態: 草案
> 最終確認日: 2026-12-08

## 要約

「〇〇し、〇〇する」の Step を、型の検証できる Composition として扱う設計書。各 Task が named ports を持つ。草案のため、内容は今後の設計で変わりうる。

Status: **draft**

## 1. 目的

「〇〇し、〇〇する」を単なる文章連結ではなく、Step間の型が検証できるCompositionとして扱います。

## 2. Port Contract

各Taskはnamed input/output portsを持ちます。

例:
```text
question_detector
  input.text: text
  output.is_question: boolean

help_search
  input.query: text
  output.candidates: reference/list
```

## 3. Binding

Composition Stepは前Step全体ではなく、Port単位で接続できます。

概念:
```json
{
  "bindings": {
    "query": {
      "from_step": "input",
      "from_port": "text"
    }
  }
}
```

## 4. 型不一致

直接接続できない場合:
- compatible converterを推薦
- explicit transform stepを追加
- errorを表示

します。

暗黙の危険なString化はしません。

## 5. ControlとDataを分離

「質問ならHelpを探す」は:
```text
classifier boolean
  ↓ control branch
help_search
```

です。

booleanを検索Queryとして誤接続しません。

## 6. CompositionからFlowへ

Task CompositionはAuthoring formatです。

実行時には通常Flowへ展開します。

```text
Task Step
 -> selected Method/Recipe/Capability binding
 -> Flow Node
```

## 7. 一つのModelへFusion

最初は複数Stepでも、後からMulti-task/Fused Modelへ最適化できます。

ただしCompositionの意味契約は維持します。

## 8. Shell/GUI共通

GUIで作ったCompositionもShellで作ったCompositionも同じJSONを使います。

表示文だけがja/enで異なります。