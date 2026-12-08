# Method / Recipe Resolution
> 目的: Recommendation の結果を、Project から再現できる Resolved Decision として保存する解決の流れを定める設計書。
> 状態: 草案
> 最終確認日: 2026-12-08

## 要約

Recommendation の結果を、Project から再現できる Resolved Decision として保存する解決の流れを定める設計書。草案のため、内容は今後の設計で変わりうる。

Status: **draft**

## 1. 目的

Recommendation結果をGUI内の一時状態にせず、Projectから再現できるResolved Decisionとして保存します。

## 2. Resolution Pipeline

```text
Task
 + Dataset profile
 + Resource budget
 + Runtime/Export target
 + User preference
       ↓
Method candidates
       ↓
Recipe candidates
       ↓
Compatibility filtering
       ↓
Ranking
       ↓
User selection / Auto selection
       ↓
Resolved Method Decision
```

## 3. Hard constraintとPreference

Hard constraint例:
- offline required
- max RAM
- required export format
- required runtime
- deterministic output required
- dataset contract incompatibility

満たさない候補はRanking前に除外します。

Preference例:
- 軽さ
- 速度
- 品質
- 柔軟性
- 学習時間

Preferenceは順位へ影響しますが、候補を必ず除外するとは限りません。

## 4. 保存するもの

Resolved Decisionは:
- task reference
- selected method provider
- selected recipe
- rejected candidates and machine-readable reasons
- recommendation score summary
- user override
- constraints snapshot
- provider/recipe version

を保存できます。

## 5. User override

推薦1位以外を選んでもErrorではありません。

ただしHard constraintに反する場合はWarningまたはBlockします。

## 6. 再Open

Project再Open時は、保存済みResolved Decisionを優先します。

新しいProvider/Recipeが追加されても勝手に変更しません。

利用者が「再推薦」を選んだ時だけ再評価します。

## 7. Drift

Provider versionやRuntime環境が変わり互換性が失われた場合:
- previous selectionを表示
- incompatibility reasonを表示
- alternativeを再推薦

します。

## 8. Auto mode

BeginnerのSafe Autoでは、Hard constraintsを満たす候補からRecommendation Engineが選べます。

選択結果は必ずProjectへ保存し、後からAdvanced画面で確認・変更できます。