# 図パネル照合ノート（collation）

対象表: `results/tables/collation_panels.tsv`（36行）。一次資料（本文・凡例・Methods・補足・公開コード）のみを使った。取得物は `/data/rba3/raw/literature/ft/collation/<short_name>/` に保存した（コミット対象外）。図から読んだ値は「digitized」と明記している。明記されていないことは「記載なし」とし、推測では埋めていない。

## CellChat (Jin et al., Nat Commun 2021; 10.1038/s41467-021-21246-9)
- **Supp. Fig. 10**: SingleCellSignalR と iTALK の「false positive」率。偽陽性は「CellChatDB の多量体相互作用の一部のサブユニット対だけを検出したもの」と定義されている（例: Tgfb1–Tgfbr1 のみで Tgfb1–Tgfbr2 なし → 1件）。正解は Methods に "based on our curated CellChatDB database" と明記されており、開発者自身の DB である。
  - 図の棒ラベル（digitized）: SCSR は Wound 8.6 / E13 10.9 / E14 10.2 / DC_Placode 12.6 / Average 10.6%、iTALK は 18.8 / 9.7 / 18.9 / 9.9 / Average 14.3%。
  - Average は4値の単純平均と一致する（10.575、14.325）。
  - **分母は記載なし**。凡例は「tool が推定した相互作用の %」と書くだけで、計数単位（ユニーク LR か、細胞群ペア×LR か）や、CellChatDB にない予測の扱いも書かれていない。
  - DC_Placode は E14.5 の部分集合なので、4データは独立ではない。
  - 各ツールは自前の DB で実行されている（Supp. Note 3: SCSR v0.0.1.46 は mus musculus 指定、iTALK v0.1.05 は mouse→human 変換、CellPhoneDB v2.0.04 は mouse→human 変換で iterations=100）。
- **Supp. Fig. 11a/b, Fig. 4 + Supp. Table 1, Supp. Fig. 12/13**: すべて native DB。
  - 11a の重なり率は「共有数 / 2手法の少ない方の数」（細胞群ペア単位）。異なる DB の間で LR の同一性をどう照合したかは記載なし。
  - 11b は自分の全データ出力を参照とする一貫性指標で、Methods にも "consistency rather than accuracy" とある。
  - Supp. Table 1 では CellChat と SignalR の共有数が16行すべてで0。
  - Supp. Fig. 12c の p 値（digitized）: CellChat 0.003/9e-05、CPDB 0.0002/4e-05、iTALK 0.084/0.13、SCSR 0.081/0.11。
  - 「隣接/遠隔」は著者が解剖学的に「likely not spatially adjacent」と指定したもので、空間計測ではない。100 の細胞群ペアは同じ4集団を共有している。
- **Supp. Fig. 17**: CellChat 単体で、平均化関数を変えたときの LR 数を比べている（package behaviour）。本文の「約15%多く脱落」に対し、digitized 値の差は 11.4〜21.2 pt。
- **再実行に必要なもの**: 4データの前処理と細胞群ラベル、比較ツールの出力、complex 照合スクリプト、分母の定義。公開されているのは GEO データ、CellChat パッケージ、Supp. Data 1 の LR リスト（DC_Placode）だけ。

## LIANA (Dimitrov et al., Nat Commun 2022; 10.1038/s41467-022-30755-0)
- **Fig. 5A/B**: 16 resource × 7 method の全組合せで、top 1000 の Jaccard を見ている。
  - 同じ resource で手法を変えた場合の中央値は 0.045–0.112（中央値 0.080）。同じ手法で resource を変えた場合は 0.085–0.132（0.119）。
  - 正解はない。DB は OmniPath 経由の pre-harmonized で、コード上 `select_resource("all")[-1]` により各手法本来の "Default" を除外している。
  - 手法側にも改変がある: NATMI/SCSR/Connectome では complex を分解、CellPhoneDB は LIANA による再実装、logFC Mean と Crosstalk は LIANA 実装、SCSR と NATMI は改変 fork、CellChat は smoothing なし。
- **Supp. Fig. S12/S20（Supp. Note 2）**: top 1% でも傾向は同様。非特異的スコアにすると手法間 0.519–0.569、resource 間 0.034–0.116 となり、関係が逆転する。
- **Fig. 6A/B**: consensus（全手法の RRA）を含めて評価している。DB は全手法 OmniPath。
  - 6A のサイトカイン活性（CytoSig）は同じ scRNA の pseudobulk から推定しており、入力由来の代理指標である。
  - 6B の Visium colocalization は別モダリティだが、scRNA 参照で deconvolution している。
- **再実行**: saezlab/ligrec_decouple（comparison/ 以下の R スクリプト）、Zenodo 6531218（source data と前処理済み出力）、LIANA 版（Zenodo）が揃っている。今回は再実行していない。

## ESICCC (Luo et al., Genome Res 2023; 10.1101/gr.278001.123)
- **Fig. 11B**: 同じ手法（RNAMagnet / CellChat / scSeqComm）に 13 DB を組み合わせ、overall accuracy の順位で比べている。
  - overall accuracy は Text S3 によると DLRC・CAGE AUPRC・proteomics AUPRC をそれぞれ min–max 尺度化して平均したもの。Fig. 11 でこの値をどう再計算したか（データ、尺度化の母集団）は**記載なし**。
  - 順位（digitized、低解像度で不確実）: CellChat は CellChatDB（native）で 11/13 位、CytoTalkDB で1位。RNAMagnet は CellPhoneDBLR で1位、native DB で4位。
- **Fig. 11C**: 同じ DB で15手法を比べている。Default / CellChatDB / CellPhoneDBLR の各列で、順位は列内での相対値。
- **分母**: Step5 のコード上、CAGE と proteomics のラベルは各手法が予測した LR 行にだけ付与され、AUPRC は sender–receiver ごとに計算される。したがって DB が変わると評価母集団も変わる。
- **再実行**: CCCbank と ESICCC の Step0–9 は公開されているが、Fig. 11B–C のスクリプトと数値表はない。DLRC 用の ST、PBMC、CAGE、proteomics の各データは公開されている。

## DcjComm (Genome Biol 2024; 10.1186/s13059-024-03385-6)
- **Fig. 3**: native DB と既定 cut-off で比べている（"by their own default cut-offs"）。
  - LR 数には正解がない。DcjComm は下流解析で各ペア top 500 に切り詰めている。
  - F1 の正例は「比較手法間で共有された CCC」（consensus）、Jaccard は「重なるほど正確」という前提。パスウェイ数は「多いほど良い」という前提。
  - 定義が載っている Supp. Note S8 は未入手。
- **Fig. S14/S17**: 4手法すべてを DcjComm-DB に統一しているが、これは DcjComm 自身の native DB である。本文の数値は Table S10/S11 の DcjComm-DB 行と一致する。ただし Tabula の scMLnet は本文 3608、表 3680。
- **Table S10/S11**: raw DB と DcjComm-DB を並べた比較。本文は「全手法で増えた」と書くが、表では次の値になっている。
  - S10 Guerrero の NicheNet: pathway 4645 → 4259（減少）。
  - S10 Wang の CellCall: 1656 → 1656（変化なし）。
  - S11 Tabula の NicheNet: 3940 → 1166（減少）。
  - S11 Deng の CellCall: LR 23 → 15、pathway 3293 → 2847（本文も例外と記載）。
- **未入手**: Additional file 1（Supp. Notes, Figs S1–S22）。Europe PMC の zip が途中で切れ、出版社側でもブロックされた。Table S10/S11 は Additional file 2（xlsx）から読んだ。

## 空間 CCI ベンチマーク (Ku et al., Genome Biol 2026; 10.1186/s13059-026-04063-5)
- **DB**: native-DB と common-DB（CellChatDB, CellPhoneDB, CellTalkDB, FANTOM5, Ramilowski, CellNESTDB 等の積集合; Fig. S32）。
  - シミュレーションは common-DB だけで行い、single-chain 対に限定している。実データは両方を並べる（"wherever technically feasible"）。
  - common-DB のサイズは本文に記載なし。実データの common-DB にも single-chain 制限がかかるかは記載なし。common-DB の結果が再実行によるのか、出力をフィルタしたものか（"restricting"）も明記されていない。
- **実データの正解**: 著者が文献から編んだ組織別パスウェイ（silver standard; Tables S1–S4）。
  - 予測パスウェイは、有意 LR の遺伝子集合を KEGG で富化して得る。背景は「その手法が評価した全 L/R 遺伝子」なので DB に依存する。
  - silver standard を結果より前に編んだか後に編んだかは記載なし。
- **値**:
  - Fig. 3B（IPMN, native）平均 F1: CellNEST 75.7, SpaCCI 75.7, COMMOT 72.0, CPDB v3 71.4, SpatialDM 31.7%。
  - Fig. 3D（DLPFC Jaccard）: SCOTIA 83.7, CPDB v3 75.2, COMMOT 71.7, SpaCCI 68.1, CellNEST 62.7%。
  - S33–S36 では common-DB にすると多くの手法で F1 が下がる。COMMOT と SpatialDM は IPMN common-DB で有効な予測がない。
  - シミュレーション（Fig. 2）の正規化 F1: SpaCCI 92.7%（single-cell）、82.1%（spot）。
- **事実として記録**: SpaCCI の引用 [23] は本ベンチマークの著者（Bernard V, Ku LT）による。本文の S36 参照（common-DB の Jaccard を "S36B" と記載）は凡例（S36C）と食い違う。
- **再実行**: GitHub LitingKu/Benchmarking-CCI と Zenodo 18968206 が記載されている（今回は未確認）。

## Giotto (Dries et al., Genome Biol 2021; 10.1186/s13059-021-02286-2)
- **Fig. 5c–d**: spatCellCellcom（空間 permutation）と exprCellCellcom（ラベル permutation）の順位を比べ、AUC = 0.43。
  - DB は両方とも FANTOM5。
  - 参照は空間版自身の上位順位なので、正確さではなく「Giotto の2モード間の不一致」を測っている（proxy_from_inputs）。
- **再実行**: Giotto v1.0.2、Docker、seqFISH+ データは公開されている。Fig. 5d 専用のスクリプトは特定していない。

## SpaHCC (PLoS Comput Biol 2026; 10.1371/journal.pcbi.1014835, PMC13674867)
- Europe PMC で "SpaHCC" を検索して特定した。**公開版には「Supplementary Fig. S11」が存在しない**（S1–S4 Fig、S1–S12 Table のみ）。最も近いのは S11 Table で、COMMOT シミュレーション21件での空間 ablation（pure non-spatial / full SpaHCC）のサンプル別 AUROC。
  - 再計算した平均は 0.6947 / 0.5225（報告値 0.695 / 0.523）。
- 本文 Fig. 3A の値: spatial-encoder-only 0.917、COMMOT 0.917、CellNEST 0.625、CytoSignal 0.799、Giotto 発現版 0.873、Giotto 空間版 0.438。
- シミュレーション評価で使った LR セットと比較手法の DB は記載なし（S2 Table 未入手）。
- **再実行**: S11 Table（2変種の値）と、記載されたコード（github dongwu2/paper-code、未確認）。

## scSeqCommDiff (NAR Genom Bioinform 2025; 10.1093/nargab/lqaf084, PMC12204404)
- Europe PMC で "scSeqCommDiff" を検索して特定した。
- **Fig. 2**: scSeqCommDiff 単体で、比較手法はない。Kuppe MI データの top 250 条件特異的相互作用数と、Visium co-localization（原著の MISTy）との Pearson R を見ている。
  - 細胞間シグナルのみ: control 特異的 0.046 / −0.019、ischemic 特異的 −0.22 / 0.26。細胞内も加えると 0.13 / −0.18、−0.38 / 0.43。R の p 値はなし。
  - C の p 値は 2.66e-27（本文は "< 2.2e-16"）、D は 0.017。
- Fig. 2 で使った LR DB は記載なし。ConnectomeDB2020 を全ツール共通にしたのは DES ベンチマーク（Fig. 3）だけ。
- **再実行**: パッケージ（gitlab、Zenodo）、データ、co-localization 値（原著）は公開されている。解析スクリプトは未確認。

## scTensor (Tsuyuzaki et al., BMC Bioinformatics 2023; 10.1186/s12859-023-05490-y) — 同一規則で監査
- **Fig. 3a/b**: 90 シミュレーションのうち E10 の30件で、AUCPR と MCC を one-to-one と many-to-many で比べている。
  - 比較スコアはすべて著者による再実装で、同じ合成 LR 対を使う（pre_harmonized）。
  - 正解は著者のシミュレータで生成した「L と R がともに DEG」の CCI。many-to-many 形式は scTensor が仮定するハイパーグラフ構造と一致する。
- **ランク**: RSS 閾値 0.8 で推定しており、真の CCI 型数は与えていない（sctensor.R）。
- **正解の使用**: 本文は「CaH と ground truth の組合せのうち指標が最大のものを使った」と明記している。公開コード（ROCAUCF2）では、真の CCI パターンごとに AUCPR 最大の CaH を選び、MCC/FPR/FNR も同じ CaH で計算している。他のスコアは1本のスコアベクトルを各パターンに当てるので、他パターンの真の CCI は負例扱いになる。scTensor だけが正解を使って出力を選ぶ、非対称な評価である。
- **値**: 図と本文は定性的な記述だけ。数値は Additional files 3–12 にあるが、Europe PMC が HTTP 500 を2回返し、出版社もブロックしたため未入手。
- **再実行**: rikenbit/scTensor-experiments（synthetic_datasets）でシミュレーションから評価までのコードは揃っている。今回は再実行していない。

## 取得状況
- 本文 XML は9本すべて取得した。補足資料は次のとおり。
  - 完全に取得: CellChat（既存の取得物をコピー）、LIANA、ESICCC（2回目の起動で取得）、Spatial ベンチマーク、Giotto、scSeqCommDiff。
  - 一部のみ: DcjComm（Additional file 2 のみ、Additional file 1 は欠落）、SpaHCC（s004 と s007–s015 = S4 Fig と S3–S11 Table。S1–S3 Fig、S1–S2 Table、S12 Table は欠落）。
  - 取得不可: scTensor（Additional files）。

## 照合の検算（主担当による再確認）
- scTensor 2023 の評価コード（rikenbit/scTensor-experiments be6b57c, `synthetic_datasets/src/Functions.R`）を直接読んだ。
  - `ROCAUCF2`（L2243–）は真の CaH パターンごとに全 CaH のスコアで AUC/AUCPR を計算し、最大のもの（`which(max(tmp)==tmp)[1]`）を採用する。MCC/FPR/FNR も AUCPR 最大の CaH で計算する。scTensor 系だけが `ROC_AUC_BIN_F_sctensor` / `_previous_sctensor`（L2392, L2283）からこれを呼ぶ（L2304, L2423）。
  - 他手法は `ROC_AUC_BIN_F`（L2138–）で 1 本のスコアベクトルを各真パターンに当てる。
  - 以上の読みは監査エージェントの記述と一致する。正解を用いた出力選択（oracle selection）として、他の全手法と同じ規則で「比較の非対称」に分類する（判定 P: other_methods, 正解循環なしだが評価選択が正解依存）。数値表（Additional files 3–12）は未入手。

### scTensor 2023 の記述の改訂（2026-12-27）
- 前提の追記: scTensor は複数の CaH パターンを出す教師なし分解（可視化・探索用）で、1 本のスコアを出す手法と比べるには CaH と真パターンの対応付けが必要。原著本文はこの対応付け（指標が最大の組合せ）を開示している。
- 論点の整理: (1) 対応付けが正解に依存し（oracle）、同じ CaH が複数の真パターンに使われ得る（一対一でない）。(2) 比較手法は 1 本のスコアを各真パターンに当て、他パターンの真の CCI を負例として数える。非対称の中心は (2) の負例定義にもある。
- 判定は P（比較の非対称）のまま。意図・動機は記述しない。結論の頑健性は SX1（amendments A008）で検証する。

### scTensor 2023 の記述の再改訂（2026-12-28, amendments A010）
- 著者（ユーザー）との議論を受けて、上の「非対称」の記述を改める。scTensor は多パターンを出す分解で、比較手法は 1 本のスコアを出すだけなので、出力形式が異なり同じ条件の比較はそもそも成立しない。原著の評価は「正解に似たパターンを出せるか（ポテンシャル）」を測るもので、対応付けは本文に開示されている。これを欠陥とは扱わず、「共通の物差しでの優劣ではない」とだけ記す。
- SX1 は公開コードの再実行による (a) の再現性確認に限定する。判定 P は維持。
