## PTCG AI Battle Challenge — 有力エージェント一覧

### スコア上位の注目エージェント

| ノートブック名 | スコア | 投票 | 備考 |
|---|---|---|---|
| MultiPly Agent (Best: 940 LB) | **945.4** | 7 | 現状もっとも高スコア。LBベストは940台 |
| 🤖 Rule-based, not psychic: Alakazam (Best: 5th) | **799.6** | 49 | ルールベース、フーディン軸。LB5位実績 |
| 🐉 Phantom Dive or Go Home: Dragapult ex Deck | **761.2** | 8 | ドラパルトex軸、直近更新（10時間前） |
| ルールベースエージェントのメガルカリオexデッキ (日本語) | **730.9** | 38 | メガルカリオex、サンプルの改良版 |
| [Beginner Guide] From Deck List to First Valid Sub | **671.2** | 22 | 初心者向け入門ガイド兼エージェント |
| A Sample Rule-Based Agent Mega Lucario ex Deck | **600** | 438 | 公式サンプル（最多投票・ピン留め） |
| A Sample Rule-Based Agent Dragapult ex Deck | **600** | 207 | 公式サンプル（ピン留め） |
| Poke mon Go Stratergy challenge (DGSW.) | 524.1 | 0 | — |
| A Sample Rule-Based Agent Mega Abomasnow ex Deck | 509.6 | 55 | 公式サンプル（ピン留め） |

### 注目度が高い基盤・参考ノートブック（スコア表記なし）
- **Reinforcement Learning and MCTS sample code**（投票423、ピン留め）— 強化学習＋MCTSの公式サンプルコード。多くのRL系エージェントの土台。
- **A Sample Rule-Based Agent Mega Lucario ex Deck**（投票438）— もっとも投票が多く、ルールベースの標準的な出発点。
- **PTCG Tiny RL to Submission Baseline Guide**（投票34）— RLベースラインから提出までの導線ガイド。

### 傾向のまとめ
現時点で **スコア最高は MultiPly Agent（945.4）** で頭一つ抜けています。次点グループはルールベースの **Alakazam（799.6）** や **Dragapult ex（761.2）**、**Mega Lucario ex（730.9）** で、いずれも特定デッキに最適化したルールベース型が中心です。アプローチとしては、公式サンプルのルールベース（Mega Lucario / Dragapult / Mega Abomasnow、いずれも基準スコア600前後）を改良する流れと、**RL＋MCTSのサンプルコード**を土台に学習型を組む流れの2系統が主流になっています。

---

補足: 一部のノートブック（Lucario v3 Anti-Crustleやリソースバランス系など）はリストにスコアが表示されていなかったため上表には含めていません。各ノートブックの中身（具体的な戦略ロジックやデッキ構成）まで詳しく見たい場合は、対象を指定いただければ個別に開いて整理します。どれを深掘りしましょうか？