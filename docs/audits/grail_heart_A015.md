# GRAIL-Heart（PMID 42656714）公開コードの監査: 評価ラベルは推定時の入力に入っているか

作成 2026-12-30。担当は AI エージェント（主担当の依頼による単独の小課題）。台帳・原稿・既存スクリプトは編集していない。

## 1. 範囲と結論の要約

対象は公開コード https://github.com/Tumo505/GRAIL-Heart の commit b876f4c である。この版が論文の値を出した版と同一かどうかは未確認とする。下の 2.3 に、同一でないことを示す点（モデルのパラメータ数の不一致）と、同一の実行を特定できた点・できなかった点を分けて書く。

確認できたこと。

1. 公開コードの三つの経路（成分除去 `ablation_study.py`、比較 `benchmark_comparison.py`、最終モデル `train.py`）のすべてで、評価ラベルと同じ二値の配列が `edge_type` として GRAIL-Heart の入力に入る。モデルは `edge_type` で注意機構のパラメータを引く。小さなグラフと全切片の両方で、`forward` の直前の `edge_type` と評価ラベルの一致率は 1.0 だった。
2. ラベルはリガンド・受容体の対ごとの外部の正解ではない。空間グラフ（k=6）の辺ごとに、対の表の少なくとも一つの対について、始点スポットでリガンド、終点スポットで受容体の発現が閾値を超えるとき 1 とする。陽性率は切片ごとに 0.968–0.9999 である。
3. 論文 Table 7 の値は公開 CSV と丸めの範囲で一致する（R2 の 1 か所は切り捨てで一致）。Table 17 は、比較手法 6 行が比較用 CSV と一致し、GRAIL-Heart の行だけが別の実行（最終モデルのテスト値ファイル）と一致する。評価した辺も別である（比較手法は RA 切片、GRAIL-Heart の行は SP 切片と算術的に一致）。
4. 再実行では、ラベルを入力に入れた設定の AUROC は、入力を遮断して学習し直した設定より高かった（成分除去の経路で 8 シードすべて、比較の経路で 4 シードすべて）。値は 4 節に示す。論文の値への寄与は、論文の実行を再現できていないので数値としては主張しない。
5. 比較手法のうち CellPhoneDB 風・CellChat 風の採点（著者による再実装）は、テスト切片の列を最初の切片の遺伝子名で引いている。テスト切片自身の遺伝子名で引き直すと AUROC は 0.624 → 1.000、0.429 → 0.772 に変わった。

## 2. 読んだもの

- 論文全文: `/data/rba3/raw/literature/ft/42656714/full.xml`（PMC13507811、既存のキャッシュ）。Table 6, 7, 16, 17, 18, 19, 22 と本文の該当箇所。
- 公開コード（読み取り専用）: `/data/rba3/src/recheck3_scope/42656714/code`。`ablation_study.py`、`benchmark_comparison.py`、`train.py`、`evaluate_test.py`、`src/grail_heart/models/{grail_heart,gat_layers,predictors}.py`、`src/grail_heart/training/trainer.py`、`src/grail_heart/data/{datasets,graph_builder,cellchat_database}.py`、`enhanced_inference.py` の重み読み込み部、`configs/*.yaml`、`outputs/` の CSV と YAML。
- 著者の公開物（新規に取得、`/data/rba3/raw/grail_A015/hf/`）: デモ用スペースの重み `model/best.pt`（sha256 bf5a7eeb…71a72）と対の表 `demo_data/lr_database_cache.csv`（22,234 対、sha256 9c2218de…00dd）、モデル用リポジトリの最終モデルの学習ログ（イベントファイル 2 個）。
- データ（新規に取得、`/data/rba3/raw/grail_A015/HeartCellAtlasv2/`）: Heart Cell Atlas v2 の Visium 6 ファイル `visium-OCT_{AX,LA,LV,RA,RV,SP}_raw.h5ad`（sha256 は `/data/rba3/raw/grail_A015/sha256.txt`）。

### 2.1 Table 7 の経路（`ablation_study.py`）

行番号と引用は `results/tables/grail_code_evidence.tsv`（43 行、スクリプトが行番号と文字列の一致を検査済み）。要点を並べる。

| 段階 | 位置 | 引用 |
|---|---|---|
| グラフの辺 | ablation_study.py:854 | `graph = graph_builder.build_from_dataset(ds)` |
| ラベルの規則 | ablation_study.py:877–881 | `lig_expr = graph.x[source_cells, lig_idx] > 0.1` / `rec_expr = graph.x[target_cells, rec_idx] > 0.1` / `lr_labels[lr_mask] = 1.0` |
| ラベルを入力へ複写 | ablation_study.py:884 | `graph.edge_type = (lr_labels > 0.5).long()` |
| 同じ配列を目的変数に | ablation_study.py:886 | `graph.lr_labels = lr_labels` |
| 二つの設定 | ablation_study.py:231–232 | `{'name': 'spatial_only', 'n_edge_types': 1},` / `{'name': 'dual_edges', 'n_edge_types': 2},  # baseline` |
| 学習時・検証時の入力 | ablation_study.py:419, 632 | `batch.edge_type = batch.edge_type.clamp(0, n_edge_types - 1)` |
| 検証時の順伝播 | ablation_study.py:634 | `outputs = model(batch, run_inverse=False)` |
| 検証時の目的変数 | ablation_study.py:640 | `all_lr_targets.append(batch.lr_labels.cpu())` |
| モデルが読む | grail_heart.py:255, 269 | `edge_type = data.edge_type if hasattr(data, 'edge_type') else None` / `z_gat = self.gat(z, edge_index, edge_type, edge_weight)` |
| 注意機構 | gat_layers.py:62, 181–182 | `self.att_src = nn.Parameter(torch.Tensor(n_edge_types, heads, out_channels))` / `att_src = self.att_src[edge_type]  # [E, H, C]` / `att_dst = self.att_dst[edge_type]  # [E, H, C]` |

- `spatial_only` では `clamp(0, 0)` により `edge_type` はすべて 0 になる。`dual_edges` では `clamp(0, 1)` なのでラベルがそのまま残る。
- 二つの設定で辺の集合は同じである（空間の近傍辺のみ。リガンド・受容体の辺は追加されない）。違うのは辺の種類の値、すなわちラベルを渡すかどうかである。
- `gat_layers.py:66` の `edge_type_embed` は定義と初期化（82 行）だけで、他に使われていない。ラベルが効く経路は注意係数の添字（181–182 行）である。
- 読み込むファイルは 3 個（838 行 `for f in h5ad_files[:3]:`）、最後の 1 個が検証用（900 行）。報告値は検証用グラフの再構成損失が最小のエポックの値で（476 行）、別のテスト用グラフはない。

### 2.2 Table 17 の経路（`benchmark_comparison.py`）と最終モデルの経路（`train.py`）

- ラベルの規則と複写は同じ（benchmark_comparison.py:869–873, 876–877）。読み込むファイルは 4 個（830 行 `for f in h5ad_files[:4]:  # Limit for benchmark speed`）、最後の 1 個がテスト用（891 行）。Table 7 のコードとはファイル数が違う。
- GRAIL-Heart だけが `edge_type` を読む（612 行 `outputs = model(batch, run_inverse=False)`、753 行で 2 種類の辺を指定）。MLP、GCN、GraphSAGE、単一課題 GAT のクラス定義（225–478 行）に `edge_type` の参照はない。
- CellPhoneDB 風・CellChat 風の採点は同じ対の表を受け取る（721, 724 行）。列の対応は 5 節。
- 最終モデルの経路でも同じである。`train.py:196, 199` で発現条件（閾値 0.0）から `edge_type` を作って入力とし、`trainer.py:305` の `targets['lr_targets'] = (data.edge_type == 1).float()` で入力そのものから目的変数を作る。切片ごとのグラフ全体を無作為に分ける（`train.py:207–211`）。

### 2.3 論文の表・公開ファイル・実行の対応

表は `results/tables/grail_reported_vs_released.tsv`（報告値と公開ファイルの値）と `results/tables/grail_run_identification.tsv`（実行の特定）。

- **Table 7**: 公開 `outputs/ablation/combined_results.csv` の AUROC 0.5861480738 と 0.8619512544 は、論文の 0.586 と 0.862 に丸めて一致する。AUPRC、Pearson も一致。R2 の 0.8185008 は丸めると 0.819 で、論文の 0.818 とは切り捨てで一致する。
- **Table 17 の比較手法 6 行**: `outputs/benchmark_final/benchmark_results_20260111_073044.csv` と 4 指標すべてで丸めて一致する。
- **Table 17 の GRAIL-Heart の行**（0.9425, 0.9999, 0.9994, 0.9997）: 同じ CSV の GRAIL-Heart の値（0.97653, 0.99982, 0.98541, 0.99261）とは一致しない。`outputs/final_model/test_metrics.yaml`（0.942547, 0.999993, 0.999363, 0.999682）と一致する（AUPRC は切り捨てで一致）。これは論文 Table 6 の値でもある。Table 18 と Table 19 の GRAIL-Heart の値（R2 0.876、推論時間 0.11 秒）は比較用 CSV の方と一致する。つまり Table 17 の GRAIL-Heart の行だけが別の実行に由来する。
- **比較用 CSV の実行の特定**: 当方の再実行（ファイル名の順で AX, LA, LV を学習、RA をテスト、最初の切片 AX の遺伝子名、公開の対の表）で、CellPhoneDB 風・CellChat 風の AUROC が公開 CSV と倍精度の全桁で一致した（0.6241180170313347、0.4293849264231476）。テスト切片の陽性率 45,266/45,568 も CSV の値と一致する。データ、対の表、ファイル順、テスト切片、遺伝子名の扱いは特定できた。
- **比較用 CSV と公開コードの版**: 同じスクリプトを b876f4c で実行すると GRAIL-Heart のパラメータ数は 1,470,343,025 で、CSV の 1,469,618,033 と違う。比較手法 4 種のパラメータ数は一致する。CSV の GRAIL-Heart の行を出したモデル定義は b876f4c と同一ではない。
- **成分除去 CSV**: 当方の再実行のパラメータ数（1,469,683,770 と 1,469,686,074）と選ばれたエポック（29）は CSV と一致する。CSV の正解率に辺の数を掛けて整数になる切片は LV だけなので、検証切片は LV と特定できる。AUROC は桁までは再現しない（別の計算機と別の版のライブラリでの学習）。
- **最終モデルのテスト値（0.9425）**: 正解率・適合率・再現率を同時に満たす整数の組は SP 切片（54,974 辺、陰性 6 辺）だけで、TP 54,938、FP 5、FN 30 になる。AUROC × 陽性数 × 陰性数 は 310,859.5 で、半整数になる。評価した辺は SP 切片全体と算術的に一致する。陰性は 6 辺である。重みは公開されておらず特定できない。
- **公開の重み**: デモ用スペースの `best.pt`（エポック欄 153、読み込み後 12,242,493 パラメータ）を SP 切片で評価すると AUROC 0.8755306 で、`outputs/test_metrics.yaml`（リポジトリ最上位の出力フォルダにある別のファイル）の 0.8755306117 と一致した。0.9425 を出す切片はない（AX 0.9933、LA 0.8281、LV 0.9588、RA 0.9951、RV 0.9997、SP 0.8755）。この重みは 0.9425 の実行の重みとは確認できない。
- **学習ログ**（`results/tables/grail_final_model_logs.tsv`）: 最終モデルの後のログは 125 エポックで、論文 Table 16 の 125 と合う。このログは学習ステップ 321 から始まっており、再開された実行である。公開の重みのエポック欄 153 との関係は公開物からは決められない。
- スポット数の合計 42,654 は論文 Table 16 と一致する。辺の数（当方 273,672、論文 682,948）は一致せず、理由は未確認。
- 論文は「両遺伝子が細胞の 5% 以上で検出される対に絞る」設定（`min_detection_fraction`）を述べるが、b876f4c のコードにこの名前はなく、ラベル作成部にもこの絞り込みはない。

## 3. 最小検証（学習済みモデルの性能ではない）

`scripts/grail/minimal_check.py`、結果 `results/tables/grail_minimal_check.tsv`。LV 切片から両クラスを含む小さなグラフ（46 辺、陽性 29）を切り出し、未学習のモデル（seed 42）で公開コードの評価関数を呼んだ。評価ラベルは別に複写して sha256 で固定し（c7fb70b0…b3f4）、`forward` の直前（forward pre-hook）と注意層の `message` の中で入力を記録した。

| 経路 | 設定 | forward 直前の edge_type（1 の数 / 0 の数） | ラベルとの一致率 | 注意層に届いた値とラベルの一致率 | 診断用対照の AUROC |
|---|---|---|---|---|---|
| 成分除去 | spatial_only | 0 / 46 | 0.370 | 0.370 | 0.5 |
| 成分除去 | dual_edges | 29 / 17 | 1.0 | 1.0 | 1.0 |
| 比較（GRAIL-Heart） | 公開のまま | 29 / 17 | 1.0 | 1.0 | 1.0 |
| 最終モデル（trainer） | 公開のまま | 29 / 17 | 1.0 | 1.0 | 1.0 |

- 辺の順序は入力と目的変数で同じ（`edge_index` のハッシュが一致）。先頭 20 個の値も表に記録した。
- 診断用対照は「`edge_type` だけを答えとして読む」採点で、ラベルと等しいとき 1.0、すべて 0 のとき 0.5 になった。これは経路の確認であり、モデルの性能ではない。表の未学習モデルの AUROC（0.43–0.67）も性能の推定ではない。
- 注意層には自己ループ 172 本が種類 0 で追加される（`gat_layers.py:161`）。
- 最終モデルの経路では、trainer が作る目的変数と入力の `edge_type` の一致率が 1.0（目的変数を入力から作っている）。
- 全切片でも同じことを学習中の各エポックで記録した。成分除去の経路（検証 LV、63,688 辺）と比較の経路（テスト RA、45,568 辺）で、公開の設定の一致率は 1.0。

## 4. 測定

共通の条件。評価ラベルは各実行の最初に複写して sha256 で固定し、実行の前後で照合した。変えたのは入力の `edge_type` だけで、グラフ、評価する辺、分割、エポック数（公開の設定の 30）、シードの扱いは公開コードのまま。学習と選択のループは公開コードを変更せずに呼び、測定を足すだけの派生クラスを使った。AUROC のシード間の幅が大きいので、複数シードの範囲を併記する。

### 4.1 成分除去の経路（学習 AX + LA、検証 LV、63,688 辺、陽性率 0.9678）

`scripts/grail/ablation_arms.py`、結果 `results/tables/grail_ablation_arms.tsv`（8 シード × 4 条件 × 選択エポックと最終エポック）。provenance は rerun。

| 条件 | 種類 | AUROC 平均（最小–最大、8 シード） | seed 42 |
|---|---|---|---|
| 公開の dual_edges（入力 = ラベル） | 学習時のまま | 0.812（0.675–0.892） | 0.883 |
| 公開の spatial_only（辺の種類 1 個、入力すべて 0） | 学習時から遮断（パラメータ数も変わる） | 0.698（0.558–0.809） | 0.621 |
| 辺の種類 2 個のまま、入力すべて 0 で再学習 | 学習時から遮断 | 0.718（0.622–0.796） | 0.699 |
| 辺の種類 2 個のまま、切片内で並べ替えた入力で再学習（陽性率を保存） | 学習時から遮断 | 0.706（0.597–0.779） | 0.706 |
| dual_edges の同じ重みで、推論時だけ入力をすべて 0 | 推論時だけの変更 | 0.713（0.577–0.787） | 0.735 |
| dual_edges の同じ重みで、推論時だけ切片内で並べ替え（3 通りの平均） | 推論時だけの変更 | 0.698（0.600–0.773） | 0.659 |

- 公開の dual_edges は 8 シードすべてで他の 5 条件より高かった。同じシードでの差は、spatial_only に対し平均 +0.114（+0.020 から +0.263）、入力 0 での再学習に対し平均 +0.094（+0.045 から +0.185）。
- 入力 0 で再学習した 2 種類モデルと spatial_only の差は平均 +0.020（−0.069 から +0.126、8 シード中 4 で正）で、向きは定まらない。
- 公開 CSV の値は 0.586 と 0.862 で、seed 42 の再実行（0.621 と 0.883）とは桁まで一致しない。
- 「推論時だけの変更」は、ラベルを入力に学習したモデルにとって分布の外の入力であり、その低下には分布のずれが含まれる。「学習時から遮断」は別の量である。この経路では両者の平均は近かった（0.713 と 0.718）が、同じものとは扱わない。
- AUPRC は陽性率が 0.968 なので差が小さい（平均 0.991 に対し 0.984–0.985）。

### 4.2 比較の経路（学習 AX + LA + LV、テスト RA、45,568 辺、陽性率 0.9934、陰性 302 辺）

`scripts/grail/benchmark_arms.py`、結果 `results/tables/grail_benchmark_arms.tsv` と `results/tables/grail_benchmark_rerun_all_methods.tsv`。すべての手法を公開の順で実行し、条件ごとに入力だけを変えた。比較手法の値は条件を変えても同じシードで同一だった（乱数列が保たれていることの確認）。

| GRAIL-Heart の条件 | 種類 | AUROC 平均（最小–最大） | seed 42 |
|---|---|---|---|
| 公開のまま（入力 = ラベル） | 学習時のまま | 0.945（0.872–0.989、4 シード） | 0.964 |
| 入力すべて 0 で再学習 | 学習時から遮断 | 0.646（0.499–0.726、4 シード） | 0.719 |
| 切片内で並べ替えた入力で再学習 | 学習時から遮断 | 0.694（1 シード） | 0.694 |
| 公開のままの重みで、推論時だけ入力をすべて 0 | 推論時だけの変更 | 0.629（0.450–0.774、4 シード） | 0.710 |
| 公開のままの重みで、推論時だけ並べ替え | 推論時だけの変更 | 0.584（0.462–0.681、4 シード × 3 通り） | 0.650 |

- 同じシードでの差は、入力 0 での再学習で −0.299（−0.456 から −0.232）、推論時だけ 0 で −0.316（−0.505 から −0.215）。
- 同じ再実行での比較手法の AUROC は、MLP 0.841（0.794–0.882）、GraphSAGE 0.840（0.826–0.848）、単一課題 GAT 0.830（0.826–0.842）、GCN 0.806（0.801–0.810）。入力を遮断して学習した GRAIL-Heart は 4 シードすべてでこの 4 手法より低かった。
- 公開 CSV の GRAIL-Heart の値は 0.9765、論文の値は 0.9425（別の実行、別の切片）。再実行の値はどちらとも別の値であり、論文の値がどれだけ変わるかは測っていない。

### 4.3 公開の重み（推論時だけの変更）

`scripts/grail/saved_weights_arms.py`、結果 `results/tables/grail_saved_weights_arms.tsv`。重みはデモ用スペースの `best.pt`。論文の値を出した重みとは確認できていない（2.3）。ラベルは `train.py` の規則（閾値 0.0。この 6 切片では閾値 0.1 と同じ配列になった）。

| 切片 | 陰性の辺 | (a) 公開のまま | (b) すべて 0 | (c) 切片内で並べ替え（3 通りの平均） |
|---|---|---|---|---|
| AX | 655 | 0.993 | 0.956 | 0.927 |
| LA | 321 | 0.828 | 0.754 | 0.712 |
| LV | 2,051 | 0.959 | 0.910 | 0.867 |
| RA | 302 | 0.995 | 0.980 | 0.982 |
| RV | 32 | 1.000 | 0.997 | 0.950 |
| SP | 6 | 0.876 | 0.805 | 0.857 |
| 6 切片を合算 | 3,367 | 0.861 | 0.773 | 0.689 |

- すべて同じ重みでの推論時だけの変更で、分布のずれを含む。この重みがどの切片で学習されたかは分からないので、切片ごとの値は学習に使った切片を含みうる。
- RV と SP は陰性の辺が 32 と 6 しかなく、AUROC は少数の辺で決まる。
- 最終モデルの経路（200 エポック、論文によれば約 6.5 時間）の再学習は時間の都合で実行していない。この経路について「学習時から遮断」の値はない。

## 5. 比較手法の列対応（Table 17 の CellPhoneDB と CellChat）

この二つは元のツールの実行ではなく、スクリプト内の採点規則（著者による再実装）である。

- `benchmark_comparison.py:846–847` は最初の切片の遺伝子名だけを保持する（`if gene_names is None:` / `gene_names = ds.gene_names`）。ラベルは各切片自身の列順で作る（853 行）。採点は保持した名前で列を引く（601 行 `outputs = model.predict(batch, gene_names)`、102 行）。
- 実データでの確認（`results/tables/grail_gene_order.tsv`）。各切片は別々に 2,000 個の変動遺伝子を選ぶので、列の遺伝子は切片ごとに違う。テスト切片 RA が最初の切片 AX と共有する遺伝子名は 2,000 中 522 個、同じ列に同じ遺伝子があるのは 6 列だけである。LA は 637 個と 18 列、LV は 606 個と 10 列。
- 採点のやり直し（`results/tables/grail_baseline_rescoring.tsv`、RA 45,568 辺、ラベルは同じハッシュ）。

| 規則 | 指標 | 公開 CSV | 再実行（最初の切片の遺伝子名、公開のまま） | 再実行（テスト切片自身の遺伝子名） |
|---|---|---|---|---|
| CellPhoneDB 風 | AUROC | 0.6241 | 0.6241 | 1.0000 |
| CellPhoneDB 風 | AUPRC | 0.9940 | 0.9940 | 1.0000 |
| CellPhoneDB 風 | 正解率 / F1 | 0.029 / 0.045 | 0.029 / 0.045 | 0.048 / 0.080 |
| CellChat 風 | AUROC | 0.4294 | 0.4294 | 0.7725 |
| CellChat 風 | AUPRC | 0.9929 | 0.9929 | 0.9982 |
| CellChat 風 | 正解率 / F1 | 0.993 / 0.997 | 0.993 / 0.997 | 0.993 / 0.997 |

- 名前で一致する対の数は、最初の切片の名前で 566、テスト切片自身の名前で 425。
- 正しい列で引いた CellPhoneDB 風の採点が AUROC 1.000 になるのは、採点（発現の積の最大値）が正になる条件とラベルが 1 になる条件が同じ発現と同じ対の表から決まるためである。このラベルは入力の発現と対の表から規則で計算できる。
- GNN の比較手法と GRAIL-Heart は、切片ごとに意味の違う 2,000 列をそのまま同じ入力次元として受け取る。これは全手法に共通で、今回は効果を測っていない。

## 6. 台帳との照合

修正案は `results/tables/grail_ledger_proposals.tsv`（22 行）。台帳は編集していない。補足表 S3、S6、S7 は `scripts/manuscript/build_supplementary_tables.py` により `ledger/ft_between_panels_resolved.tsv`、`ledger/ft_feature_papers_resolved.tsv`、`ledger/ft_feature_claims_resolved.tsv` の複写である。

この論文について三つを分けて記録する。

1. **対の表の共有**: コード上は一つの表である。ラベルを作り、CellPhoneDB 風・CellChat 風の採点に渡され、ラベル（= 辺の種類）として GRAIL-Heart に届く。GNN の比較手法 4 種は対の表を受け取らない。ただし二つの採点規則は別の切片の遺伝子名で列を引くので、実際に同じ遺伝子に適用されてはいない。`candidate_lr_pre = same_all` は名目上（同じ表のオブジェクト）に限って成り立つ。
2. **評価集合の固定**: 比較スクリプトの中では、全手法が RA 切片の 45,568 辺で採点される。公表された Table 17 では、GRAIL-Heart の行が別の実行・別の切片（SP、54,974 辺）の値なので、行の間で評価集合は同じではない。
3. **評価ラベルの入力への混入**: GRAIL-Heart ではあり（三つの経路すべて、一致率 1.0）。GNN の比較手法 4 種ではなし。二つの採点規則は、ラベルと同じ発現と同じ対の表の関数である。

`eval_set_post = fixed_external` は正しくない。「固定」は比較スクリプトの中でしか成り立たず、「外部」は成り立たない（ラベルは同じ対の表とその切片自身の発現から規則で作られる）。現在の語彙に合う値がないので、新しい値（規則で作った内部のラベル、提案手法の行は別の切片）を提案し、語彙を閉じたままにするなら `per_method` に注記を付ける案を併記した。`evaluation_type = roc_vs_literature` も文献由来の正解ではないので直す必要がある。

成分の主張（S7）では、主張 42656714-1（Table 7）の比較の記述を「辺の種類 1 個（すべて 0）と、2 個目の種類が評価ラベルそのものである設定の比較。辺は追加されない」に、評価の記述を「検証切片（エポックの選択にも使う。別のテストはない）、規則で作ったラベル、5% の絞り込みは公開のラベル作成部にない」に直す案とした。`circular_truth = yes` は維持し、`label_in_input = yes` の列を足す案である。D1 のままにするかは判定規則の問題なので、事実（切り替えはあるが、入れるとモデルに評価ラベルが渡る）と測定値だけを書いた。主張 -2、-3、-5 の成分除去はすべて 2 種類の辺を使うので、どの条件でもラベルが入力に入っている。主張 -6（Table 17）は、GRAIL-Heart の値が別の実行であること、GRAIL-Heart だけが辺の種類を読むことを注記する案とした。

## 7. 原条件との差

- 計算機とライブラリ: NVIDIA L40S、torch 2.4.1+cu121、torch-geometric 2.6.1、scanpy 1.10.3（`envs/rba3-grail.yml`、固定版は `envs/rba3-grail.lock.yml`）。論文は RTX 5070 Ti。著者の版は範囲指定のみで不明。
- データは 2026-12-30 に公開 URL から取得した。著者の使ったファイルと同一かは、スポット数の合計、RA の陽性率、採点規則 2 行の全桁一致、SP での公開の重みの値の一致で裏付けたが、ハッシュでの照合はできない。
- 対の表は著者のデモ用スペースのキャッシュ（22,234 対）を使った。OmniPath からの再取得はしていない。
- パッチは 1 個（`patches/42656714/01_sorted_file_order.patch`、分類 env）。`Path.glob` の順序がファイルシステムに依存するので、ファイル名の順に固定した。この順（AX, LA, LV, RA）は公開 CSV と整合した。介入（intervention）に当たるパッチは作らず、入力の変更は呼び出し側のスクリプトで行った。
- エポック数は公開の設定どおり（30）。短縮していない。
- 公開の重みは `weights_only=True` で読み、状態辞書の 3 個のキー（経路のマスクなど）は現在のモデル定義にないため読み込まれなかった。SP での値は公開ファイルと一致した。
- シードは成分除去で 8 個（42, 123, 456, 789, 1, 2, 3, 4）、比較で 4 個（42, 123, 456, 789。並べ替えでの再学習は 42 のみ）。

## 8. 未検証

- b876f4c と論文の値を出した版の同一性。比較用 CSV の GRAIL-Heart の行は b876f4c のモデル定義と合わない（パラメータ数）。
- 0.9425 を出した重み。公開されておらず、再学習もしていない。この値に対するラベル入力の寄与は測っていない。
- 最終モデルの経路で、入力を遮断して学習し直した場合の値。
- Table 8–13 の他の成分除去、交差検証（`train_cv.py:147–174` に同じ複写があることは検索で確認したのみ）、Table 22・23。
- 論文 Table 16 の辺の数 682,948 と、5% の検出割合による絞り込みの所在。
- 元の CellPhoneDB と CellChat を同じデータで動かした場合の値（対象外）。
- 再実行の AUROC が公開 CSV と桁まで一致しない理由（計算機・ライブラリの違いと推定するが確かめていない）。

## 9. 再現コマンド

```bash
cd /home/ubuntu/rba-experiments3
bash scripts/conda_create.sh envs/rba3-grail.yml          # 環境 rba3-grail
# データと公開物の取得（/data/rba3/raw/grail_A015/）
#   https://cellgeni.cog.sanger.ac.uk/heartcellatlas/v2/visium-OCT_{AX,LA,LV,RA,RV,SP}_raw.h5ad -> HeartCellAtlasv2/
#   https://huggingface.co/spaces/Tumo505/grail-heart/resolve/main/{model/best.pt,demo_data/lr_database_cache.csv} -> hf/space/
#   https://huggingface.co/Tumo505/grail-heart/resolve/main/outputs/final_model/logs/... -> hf/model_repo/
# 作業用の複写とパッチ
cp -r /data/rba3/src/recheck3_scope/42656714/code /data/rba3/runs/grail_A015/code
cd /data/rba3/runs/grail_A015/code && patch -p1 < /home/ubuntu/rba-experiments3/patches/42656714/01_sorted_file_order.patch
mkdir -p data/HeartCellAtlasv2 && ln -s /data/rba3/raw/grail_A015/HeartCellAtlasv2/*.h5ad data/HeartCellAtlasv2/
cp /data/rba3/raw/grail_A015/hf/space/demo_data/lr_database_cache.csv data/
cd /home/ubuntu/rba-experiments3
G=/data/conda/envs/rba3-grail/bin/python; P=/data/conda/envs/rba3-py/bin/python
$G -I scripts/grail/build_graphs.py                         # grail_graphs.tsv
$G -I scripts/grail/minimal_check.py                        # grail_minimal_check.tsv
$G -I scripts/grail/ablation_arms.py 42 123 456 789 1 2 3 4 # grail_ablation_arms.tsv
for m in asis zeros shuffled; do $G -I scripts/grail/benchmark_arms.py $m 42; done
for s in 123 456 789; do for m in asis zeros; do $G -I scripts/grail/benchmark_arms.py $m $s; done; done
$G -I scripts/grail/saved_weights_arms.py                   # grail_saved_weights_arms.tsv
$G -I scripts/grail/final_model_logs.py                     # grail_final_model_logs.tsv
$P -I scripts/grail/static_tables.py                        # grail_code_evidence.tsv
$P -I scripts/grail/assemble_tables.py                      # 報告値との比較、実行の特定、列対応、比較の集計
$P -I scripts/grail/ledger_proposals.py                     # grail_ledger_proposals.tsv
$P -m pytest -q tests/test_grail.py                         # 11 件
```

実行ログは `/data/rba3/runs/grail_A015/logs/`、エポックごとの記録は `/data/rba3/runs/grail_A015/ablation_arms/`、比較の実行ごとの出力は `/data/rba3/runs/grail_A015/benchmark_arms/`。

## 10. 表の一覧

| ファイル（results/tables/） | 内容 | provenance |
|---|---|---|
| grail_code_evidence.tsv | 経路ごとのファイル・行・引用 | コードの読解（引用は機械的に照合） |
| grail_reported_vs_released.tsv | 論文の表の値と公開ファイルの値 | reported / reaggregated |
| grail_run_identification.tsv | どの実行・切片・重みと一致するか | reaggregated と rerun |
| grail_graphs.tsv | 6 切片のスポット数、辺、陽性率、ラベルのハッシュ | rerun |
| grail_minimal_check.tsv | 小さなグラフでの forward 直前の検証 | rerun（未学習の重み） |
| grail_ablation_arms.tsv | 成分除去の経路の再実行と入力の対照 | rerun |
| grail_benchmark_arms.tsv、grail_benchmark_rerun_all_methods.tsv | 比較の経路の再実行と入力の対照 | rerun |
| grail_saved_weights_arms.tsv | 公開の重みでの推論時だけの変更 | rerun |
| grail_final_model_logs.tsv | 最終モデルの公開ログの要約 | reaggregated |
| grail_gene_order.tsv、grail_baseline_rescoring.tsv | 遺伝子の列順と採点のやり直し | rerun |
| grail_ledger_proposals.tsv | 三つの分けた記録と台帳の修正案 | 本監査の提案 |
