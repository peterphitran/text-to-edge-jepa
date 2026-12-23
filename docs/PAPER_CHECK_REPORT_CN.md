# 论文检查报告：Platonic Graph JEPA（ICML 2026 修订版）

> **免责声明。** 本报告由 AI 模型按照 ZLab AI Paper Checking 提示词（zlab-princeton-internal/ai-paper-checking）自动生成。报告可能有误：可能漏掉真实问题，可能把没有问题的地方标出，可能读错表格，也可能误判审稿人关心的重点。作者必须对照论文逐条人工核实每一项，再决定是否采取行动。本报告不能代替作者、合作者或导师的审阅；通过本报告的检查也不代表论文正确或已可投稿。

**日期：** 2026-12-21 · **来源：** 分支 `paper-latex`（commit dbc9025）上的 `paper/main.tex`，表格位于 `paper/tables/`，图位于 `paper/figs/`，另有 `paper/references.bib`。

**未运行的检查。** 这台机器无法编译 PDF（没有 LaTeX 或 pandoc），因此仅能在 PDF 上进行的检查没有运行：页数限制和版面（LA.1–LA.4、SUB.1）、印刷版 PDF 中的段落行数（S.2）、附录版面（AP.1–AP.3、AP.6），以及图中文字印刷大小、表格宽度、图注字号和浮动体位置（FG font size、table width、caption size、layout distance、variety）。下文的字号是根据图文件和表格源码估算的。出于同样的原因，本报告也没有 PDF 版本。

**计数有重叠。** 多个批次按不同规则检查了同一句话，所以同一个问题可能出现多次。下面的行动项已经去重。

## 摘要

| 阶段 | 检查内容 | 🔴 不通过 | 🟡 警告 | 🟢 通过 | 🔵 信息 |
|---|---|---|---|---|---|
| 2 | 机械规则（脚本 `scripts/check_paper_zlab.py`） | 0 | 99 | 54 | 65 |
| 3 | 逐条规则的 LLM 审阅（14 个批次） | 47 | 350 | 297 | 183 |
| 4 | 逐节审阅（10 个章节） | 缺点与优点，见下文 | | | |
| 5 | 参考文献核验（51 条） | 1 | 9 | 41 | 0 |

**主要问题，用平实的话说：**

1. **结论没有交代前提条件。** 引言、首图图注、摘要和结论都说门控（gate）适用于任何结构分数，在每个图上都优于固定权重，并且能帮助有监督的双塔模型。LEAP（对固定权重 2 胜 4 负）、arXiv（需要把 τ0 放宽到 500，且仅对 PGJ 如此；对双塔没有帮助；文本 + 流行度先验优于带门控的 PGJ）和 DEAL（在全部 20 组比较中胜过或持平 PGJ）与这一说法矛盾。
2. **跨图迁移既被宣传又被否定。** 引言说 "up to 98.7% retention"；§4.9 把它称为负面结果，而表 3 给出的是 99%。
3. **数字与表格不一致。** Amazon 为 0.167，而表 5 为 0.169（因此 44.3% 应为 42.6%）；"0.139 to 0.225" 与表 8 的 0.133 不符；视图控制的 0.255/0.299 与表 1 的 0.284/0.432 不符；"five regularizers"（五个正则项）但表中只有四行；表 10 的 "2 of 20" 按印出的数字应为 5；CiteSeer 的 Spectral-PPR 融合结果在各表中分别是 0.478 / 0.482 / 0.483。
4. **引用错误。** Epps–Pulley SIGReg 被归功于 `balestriero2026prh`；它实际来自 LeJEPA（arXiv:2511.08544），而该文不在 bib 中。
5. **门控的说明不足，且其动机与结果相冲突。** 正文没有给出 τ0 网格、选择指标、所选 τ0 值和校准对；"per-node reliability"（逐节点可靠性）这一动机被论文自己的校准分析否定；$d/(d+\tau_0)$ 是经典的收缩（shrinkage）形式，却没有与前人工作联系起来。
6. **语法错误：** 逗号连接句（l.300、l.366）、摘要中的悬垂修饰语（它还把映射方向说反了），以及读不通的句子（l.87、l.198、l.280、l.292）。
7. **图和表印出来太小：** 图中文字约 4–6 pt，`\resizebox` 表格约 5 pt，而图注为 9 pt。
8. **理论没有覆盖门控**，且证明中有疏漏（$Q^\star$ 转置错误、假设 $F=V$、Eckart–Young 名称误用、共享边缘分布未说明）。

## 行动项

### 必须修改（🔴）

1. **收窄门控的论断范围**：在摘要、引言第 2 段、首图（图 1）图注和结论中，说明它在哪些情况下失效（LEAP、arXiv 双塔），并说明 arXiv 需要 τ0 > 20。引文："works with any structural score"；"beats a constant mixing weight on every graph we test and also improves supervised structural scores"；"The gate also improves a supervised two-tower model"。
2. **跨图迁移：** 从引言中删去 "up to 98.7\% retention"，或把它表述为 §4.9 报告的负面结果；98.7% 无法从表 3 得出（0.409/0.413 = 99.0%）。
3. **修正与表格不一致的数字：** "(0.167 to 0.241)" 和 "44.3\%"（表 5：0.169，+42.6%）；"0.139 to 0.225"（表 8：0.133）；视图控制的 "0.255" / "0.299"（表 1：0.284 / 0.432）；"compares five alignment regularizers"（只有四行）；"by up to 0.11 on WikiCS"（$d_u=0$ 时为 0.118）；表 10 图注 "2 of 20" 以及 "18 of 20 and ties in 2"；CiteSeer 的 Spectral-PPR 融合结果 0.478（表 12）、0.482（表 14）、0.483（表 1、6、10）。
4. **为 Epps–Pulley SIGReg 引用 LeJEPA**（"LeJEPA's Epps-Pulley SIGReg"，l.194 和 l.388），并将其加入 bib。
5. **语法：** 逗号连接句 "does not help LEAP, it helps DEAL"（l.300）和 "Table~\ref{tab:webkb_signed} isolates the signed operator:"（l.366）；摘要中的 "As a label-free structural score, we map topology-only embeddings into text space"（悬垂修饰语，且映射方向与方法部分相反）；"followed after training by one regularized degree-smoothed propagation step"（l.198）；"and its training-free Spectral-PPR variant trains 4 to 20 times faster"（l.87）。
6. **名称与缩写：** "Platonic Graph Alignment (\method)" 拼不出 PGJ；定理 1 写的是 "Graph Platonic Alignment"。
7. **"popularity alone beats"** 实际是文本 + 流行度先验；请如实写明。
8. **附录中的 "All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits"** 与按时间顺序划分的 arXiv 数据集矛盾。
9. **表 15 图注** "We run the baselines with random and degree-matched candidates only"：双塔各行只有 Random。
10. **图 3 图注** "structure alone trails text cosine on the sparse citation graphs"：PubMed（RoBERTa）的柱形显示结构高于文本。
11. **在首次出现处写出 MLP 和 SSL 的全称**（"a supervised MLP and bad-view SSL on every row"）。
12. **文字大小：** 图中文字印出来约 4–6 pt（main_comparison、theory_verification、anchor_scaling、alignment_law）；tab4 和 tab6 的 `\resizebox` 把字缩到约 5 pt。请按最终宽度重新绘图并去掉 `\resizebox`。（请在编译后的 PDF 上确认。）
13. **相关工作段落 "Inductive cold-start link prediction"** 约 343–350 词（约为指南上限的 3 倍），且重述了结果；请拆分。
14. **混杂多个要点的段落**（引言 L87、L91；L276、L286、L366、L379、L392）：每段只写一个要点。

### 应该修改（🟡）

1. **在正文中说明门控：** τ0 网格（包括 arXiv 上 PGJ 放宽到 500）、选择指标、负样本集、各图所选的 τ0、校准对（$V_{obs}$ 与 LEAP 移植版中的 "validation pairs"）。并说明 DEAL 在每个种子上都选 τ0 = 20（网格边缘）。
2. **所有方法使用同一 τ0 网格**，或明确写明在 arXiv 上只有 PGJ（和 LEAP）使用了更宽的网格。
3. **调和门控的动机**（"reliability"、"higher structural variance"）与 §4.3 的跨度数校准发现；引用收缩/基于计数的加权（形式为 $d/(d+\tau_0)$）、特征加权线性堆叠（Sill et al. 2009）、推荐系统混合模型和 Link-MoE（NeurIPS 2024）；补充度数/流行度偏差方面的工作（优先连接、度数偏置和长尾 GNN）。
4. **速度论断 "4 to 20 times faster"：** 只与双塔比较；DEAL 的用时是 Spectral-PPR 的 1.4–6.1 倍且更强；在 arXiv 上 Spectral-PPR 仅快 1.8 倍。
5. **摘要 "Link-supervised structure scores higher there"** 低估了 DEAL 的领先幅度（在全部 20 组比较中胜过或持平 PGJ，包括 Cora 和 CiteSeer）。
6. **不确定性：** 表 1 没有标准差；图 4(a) 没有误差条；胜/平的计数依赖表中没有给出的 bootstrap 区间；请加上 * 标记或区间。
7. **没有对应表格的结果：** GraphSAGE-ColdStart（0.110）、Text-kNN-Struct（0.289）、Mutual-10NN（0.074–0.168）、ROC-AUC 数值。表 1 省略了 CiteSeer 和 PubMed 的 Platonic-Wiki-BERT 行。
8. **同一配置在不同表中数值不同**（表 2 与 11、9 与 10、12 与 1、8 与 1；表 1 与 6 相差最多 0.012）：说明原因（不同的运行）或统一。
9. **理论：** 增加关于门控的一节，或把理论移到附录；说明共享边缘分布；把 $Q^\star=R_SR_T^\top$ 改为 $R_S^\top R_T$；说明 $F=V$；为定理 2(b) 推导 $K_S\otimes K_\nu$；定理 3(1) 是到 PSD 锥的距离，而不是 Eckart–Young。弱化 "backed by spectral error bounds"。
10. **可复现性：** 定义 $k$、"degree-smoothed propagation step"、同配损失、同配图上的 $P_S$、一个 epoch、SIGReg 权重如何随 $B$ 缩放；在附录中补充双塔、DEAL、arXiv 划分、门控消融网格、负采样、合成世界和计时设置的条目。说明 "tuned earlier in development" 的 SIGReg 设置是否只用了验证集。在此之前，"lists all training and alignment settings" 属于夸大。
11. **局限性：** 补充 τ0 网格边缘和放宽、不完全的度数匹配、来自早期对齐器的结果、开发期间调过的 SIGReg、3 个种子、负面的跨图结果；并集中写在一处。
12. **偏离论断的小节：** "other experiments" 中六项有五项并未检验门控；考虑把它们移到附录，并把 Degree Breakdown 合并进门控一节（表 9 在出现之前就被引用了）。异配图的 "39–69%" 是把融合结果与旧的仅结构结果比较。
13. **引用：** I-JEPA 和 LeCun 被引用来支撑收敛理论（l.76）；`wang2025generalization` 被引用于它并未涵盖的链接预测用途；"corrupting the same node or subgraph twice" 并不描述 DGI/GraphMAE/MaskGAE（它们只遮盖一次）；为 WebKB 补充 GRACE/GraphCL 和 Pei et al. 2020（Geom-GCN）；为 Mutual-10NN、FastText、InfoNCE、Sinkhorn、VGAE、Adam 补充引用；`platonicreasoning` 的视图是 LLM 文本描述，而不是 "photographs"。
14. **Bib：** `samy2025leap` 发表于 LOD 2024（LNCS，2025，DOI 10.1007/978-3-031-82481-4_31）→ 应为 @inproceedings；`yu2015daviskahan` 从未被引用（引用或删除）；`lecun2022path` 的 journal 字段不规范；给标题中的专有名词加花括号以保留大写；缩短 `li2023evaluating` 的 booktitle 以保持一致。
15. **链接颜色：** `icml2026.sty` 在 hyperref 之后加载并重置了 `\hypersetup`，所以 #0071BC 的引用颜色从未生效；在它之后添加 `\hypersetup{citecolor=...}`。
16. **语言：** 约 35–50 个长句；填充词 "strictly"/"strict" 出现 9 次；"visual photographs"；"M = 128 slices" 说了 3 次；用词：delineate、lens、exhibits、"define practical scope"；时态切换（"We tried two ways"）；悬垂分词 l.244、l.263、"Comparing structure-only scores"；l.280 和 l.292 读不通；l.334 缺 "respectively"；l.304 的 "the two-tower's"；"Hugging Face"；Davis–Kahan、Epps–Pulley、Gromov–Wasserstein、Eckart–Young 应使用 en dash。
17. **未定义的缩写/名称：** SIGReg、BCE、InfoNCE、std、LeJEPA、EmbTable/EmbGCN/AnonGCN。
18. **名称一致：** "degree gate" 与 "degree-adaptive fusion"；表中的 "SIGReg"/"Spectral" 与 "SIGReg-JEPA"/"Spectral-PPR"；"Sup-MLP" 与 "Sup-MLP-Link"；大小写不一致（Mean Reciprocal Rank、Text-Attributed Graphs、"Source to Target"、"Capacity Versus View Control"）。
19. **精度：** "98.7%"、"54.0%"、"13.1×"、表 7 的用时如 "1684.0 ± 441.7"（使用 3 位有效数字）；约九处引用的差值与表中四舍五入后的值相差 0.001（"within 0.014" ×5，表 6 给出 0.013）。
20. **图：** 图 2(b) 中 bad-view 的阶跃在 β = 0.10 处下降，位于 λ_k = 0.135 线的左侧（绘图脚本中的 `step(where="pre")`）；alignment_law 印出 p = 3.3e-26，而正文称系数仅是描述性的；首图把门控的度数路径画成灰色；anchor 标题 "Lock In Rotation Q" 的断言超出了正文。
21. **表：** 没有图注说明粗体表示什么；tab9 只加粗匹配的一半；tab1、tab2、tab5 中有 `\arraystretch{0.92}`；表 10 的 "beats it in 18 of 20" 有歧义。
22. **章节结构：** `\section{Method}` 标题过于笼统；证明小节标题过长，且与定理名称不对应；附录 A 在 A.1 之前没有文字；门控小节是方法部分中最短的；JEPA 段落重述了结果。
23. **引言中的术语：** "uniform-node Epps-Pulley"、"GCV-Ridge-Polar"、"anonymous input features"、"earlier, unregularized pipeline"、"τ0 grid is widened"。
24. **BookHis：** 观测到 69% 的边，而 70% 的节点划分应保留约 49%；BookHis 的 "100 epochs" 与正文所说 SIGReg-JEPA 在此 "trains longer" 不符。
25. **摘要** 有 243 词（约 16 行）；"PGJ" 有 3 处直接写成字面量，而不是使用 `\method`。

### 建议改进（🔵）

1. 正文中的粗体（14 处 `\textbf`）；表头首字母大写；表格放在单独文件中（P.2）；bib 中有 24 行注释；缺少 `\section*{\Large Appendix}` 标题（AP.8）。
2. 报告 Cornell 上文本余弦的 ROC-AUC（0.871），这是该图上最好的结果。
3. 报告更强的 Sup-MLP（目前未调参，且输不过文本余弦），或说明原因；Sup-MLP 和 BadView-SSL 来自早期的运行。
4. 可选的 bib 润色：`reimers2019sbert` 的会议为 EMNLP-IJCNLP 2019；`skenderi2024graphjepa` 的 key 年份；`mernyei2020wikics` 的 workshop 说明。
5. 每个门控对照实验都只使用 SBERT；再加一个其他编码器会使结论更有说服力。

### 阶段 3 对阶段 2 的更正

- 阶段 2 的误报：C.5 引用作主语、`eprint`/`archivePrefix` 字段、F.4 "Cora" 前的冒号、F.6 `0.0005`，以及 cold-start、closed-form、bad-view 和 message-passing 的连字符警告。
- 阶段 2 把 C.10 判为通过是错误的（链接颜色被 `icml2026.sty` 覆盖）。
- 阶段 2 低估了 S.9（相关工作段落应为不通过，而不是警告），并漏掉了 L.6 的用词问题。

---

# 第 2 阶段：自动化机械检查

由 `scripts/check_paper_zlab.py` 根据 `paper/main.tex`、`paper/tables/*.tex`、`paper/references.bib` 和图的 PDF 生成。词数用于估算行数（双栏约每行 11 词，单栏约每行 15 词）；版面规则会在编译后的 PDF 中再次检查。

计数：🔴 不通过 **0** · 🟡 警告 **99** · 🟢 通过 **54** · 🔵 信息 **65**

### 检查计划（阶段 2.2）

| 规则 | 检查方式 | 内容 |
| :-- | :-- | :-- |
| G.1 | LLM | 为读者而写；尽量少引入新术语（Py 列出候选的自造术语） |
| G.2 | LLM | 摘要和引言中明确写出贡献 |
| G.3 | LLM | 故事中有冲突 |
| G.4 | LLM | 实验支持核心论断 |
| G.5 | LLM | 不夸大 |
| S.1 | LLM | 每段一个要点 |
| S.2 | Py+PDF | 段落长度（此处为词数；行数在 PDF 中检查） |
| S.3 | Py | 摘要长度 |
| S.4 | LLM | 引言中不写方法细节 |
| S.5 | LLM | 核心贡献所在章节足够长 |
| S.6 | LLM | 展示失败案例 |
| S.7 | Py+LLM | 讨论局限性 |
| S.8 | Py | 相关工作位于结论之前 |
| S.9 | Py | 相关工作简短，使用 \paragraph 主题 |
| S.10 | Py+LLM | 结论超出摘要的内容（此处为 n-gram 重合度） |
| S.11 | LLM | 章节标题简短、具体（Py 列出标题） |
| S.12 | Py | 无 subsubsection，无单独的 subsection |
| L.1 | Py+LLM | 删去冗长的短语 |
| L.2 | Py+LLM | 不使用自夸的词 |
| L.3 | Py+LLM | 语法和拼写，包括图注（Py：重复词、词典未收录词） |
| L.4 | Py+LLM | 句式多样；which/that/and 是否过多 |
| L.5 | Py | 没有未加引用的"普遍认为"类论断 |
| L.6 | Py | 不使用 AI 味的词 |
| L.7 | Py+LLM | 使用一般现在时 |
| L.8 | Py | 不使用缩略形式 |
| L.9 | Py+LLM | 缩写在首次出现时写出全称 |
| L.10 | Py | e.g. / i.e. 的标点 |
| F.1 | Py | 拼写、连字符和名称一致 |
| F.2 | Py | 少用破折号 |
| F.3 | Py | 仅在必要处使用粗体 |
| F.4 | Py+LLM | 仅在需要处大写（冒号之后、表头） |
| F.5 | Py | 段落标题的格式和大小写 |
| F.6 | Py | 结果的精度 |
| F.7 | Py | 数字是否使用数学模式，且保持一致 |
| LA.1-LA.4 | PDF | 孤行、页数限制挤压、浮动体位置、间距 |
| C.1 | LLM | 引用准确且最相关 |
| C.2 | 阶段 5 | 每条参考文献都经过在线核验 |
| C.3 | Py | 参考文献数量 |
| C.4 | Py+LLM | 引用密度 |
| C.5 | Py+LLM | \citet 与 \citep |
| C.6 | Py | bib 条目格式 |
| C.7 | Py | 无重复的参考文献 |
| C.8 | Py | 引用前有空格 |
| C.9 | Py | 多个引用按时间顺序排列 |
| C.10 | Py | 柔和的引用颜色 |
| AP.1 | LLM+PDF | 附录与正文遵循同一标准 |
| AP.2 | PDF | 没有近乎空白的浮动体页面 |
| AP.3 | PDF | 在附录章节边界使用 \newpage |
| AP.4 | Py | 附录中的每个引用都能解析 |
| AP.5 | Py | 每个附录章节都有文字 |
| AP.6 | Py | 附录段落不全是 1-3 行 |
| AP.7 | Py | 附录超过 5 页时提供目录 |
| AP.8 | Py | 附录以 \section*{\Large Appendix} 开头 |
| P.2 | Py | 单一的 main.tex |
| P.3 | Py | 使用方法名宏 |
| P.4 | Py | 没有过时或未使用的文件 |
| SUB.1 | PDF | 正文恰好占满页数限制 |
| SUB.3 | Py | 源码中没有注释 |
| LLM.2 | 信息 | 会议的 LLM 政策 |
| FG-General | LLM | 仅凭图和表即可读出关键论断 |
| FG-Font | Py+LLM | 图中使用无衬线字体（此处检查每个图 PDF 中嵌入的字体） |
| FG-FontSize | LLM/PDF | 图中文字大小接近图注 |
| FG-Content | LLM | 具体示例、伪代码 |
| FG-Diagram | LLM | 示意图风格规则 |
| FG-Plot | LLM | 整齐的刻度、横向布局、颜色、网格 |
| FG-Table-Lines | Py | 无竖线 |
| FG-Table-Spacing | Py+PDF | 行距 |
| FG-Table-Width | LLM/PDF | 数值列等宽、表头居中 |
| FG-Table-Bold | Py+LLM | 仅加粗每列的最优值 |
| FG-Caption-Detail | Py+LLM | 重要的浮动体配有详细图注 |
| FG-Caption-Size | Py/PDF | 图注比正文小 |
| FG-Caption-Position | Py | 图注位于浮动体下方（会议可能另有要求） |
| FG-Layout-Ref | Py | 每个浮动体都被引用 |
| FG-Layout-Distance | Py+PDF | 浮动体位于首次引用后半页之内 |
| FG-Variety | LLM/PDF | 浮动体的多样性和节奏 |
| FG-Export | Py | 矢量 PDF 图 |
| FG-Crop | LLM | 裁掉多余空白 |

### 结构

- 🟡 警告 **[S.3]** Search: "\begin{abstract}" — 摘要有 243 词，约 16 个单栏行（规则：少于 18 行；越短越好）。
- 🟡 警告 **[S.9]** Search: "\paragraph{Inductive cold-start link prediction.}" — 不计引用共 350 词（规则：6-8 行，约 100-130 词）。
- 🟡 警告 **[S.11]** Search: "\subsection{Proof of Theorem~\ref{thm:coldstart} (Cold-Start Link Error" — 标题有 10 个词；考虑改用更短、更具体的标题。
- 🟡 警告 **[S.11]** Search: "\subsection{Proof of Theorem~\ref{thm:heterophily} (Learned Linear" — 标题有 10 个词；考虑改用更短、更具体的标题。
- 🔵 信息 **[S.11]** 供审阅的章节标题："Introduction"; "Theoretical Analysis"; "Method"; "Empirical Studies"; "Related Work"; "Conclusion and Discussion"; "Complete Proofs of Theorems 1, 2, and 3"; "Implementation Details and Hyperparameters"; "Alignment-Regularizer Ablation"。小节标题："Latent-Position Graphons"; "Alignment and Nuisance"; "Heterophilic Linear Predictors"; "How Much to Trust Structure: Degree-Adaptive Fusion"; "Topology-Only Structural Encoders"; "Aligning Structure to Text"; "Experimental Setup"; "Main Results"; "The Gate across Structural Scores"; "Where Structure Helps: Degree Breakdown"; "Choosing a Text Encoder without Labels"; "Capacity Versus View Control"; "Few-Shot Anchor Scaling"; "Heterophilic Graphs"; "Cross-Graph Hub Transfer"; "Proof of Theorem~\ref{thm:align} (Graph Platonic Alignment)"; "Proof of Theorem~\ref{thm:coldstart} (Cold-Start Link Error"; "Proof of Theorem~\ref{thm:heterophily} (Learned Linear"。
- 🟢 通过 **[S.8]** 相关工作紧挨在结论之前。
- 🟢 通过 **[S.9]** 相关工作有 4 个 \paragraph 主题（规则：2-3 个，最多 4 个）。
- 🟢 通过 **[S.7]** 讨论了局限性（search: "\paragraph{Limitations.}"）。
- 🟢 通过 **[S.10]** 结论中（不含局限性）有 3% 的 5 词短语也出现在摘要中；比例高说明在重述摘要。审稿人会判断它是否增加了新的启示。
- 🟢 通过 **[S.12]** 没有 \subsubsection。
- 🟢 通过 **[S.12]** 没有章节只含单独一个 subsection。

### 段落长度

- 🟡 警告 **[S.2]** [正文] Search: "Experiments across 285 synthetic worlds and five" — 336 词，约 31 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "We use one of two structural encoders, trained on" — 16 词，不足 3 行；与相邻段落合并。
- 🟡 警告 **[S.2]** [正文] Search: "We then fuse the tower with text cosine in two ways: one" — 203 词，约 18 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "The two-tower comparison shows that the gate carries over" — 275 词，约 25 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "Table~\ref{tab:gate_candidates} asks which comparisons the" — 211 词，约 19 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "DEAL \citep{hao2020deal} is the closest prior method: it" — 262 词，约 24 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "Table~\ref{tab:cost} compares training cost over three" — 211 词，约 19 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "Of the two prior cold-start methods, DEAL is cheap: its" — 159 词，约 14 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "Table~\ref{tab:heterophilic} evaluates" — 244 词，约 22 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "Table~\ref{tab:cross_graph} fits one orthogonal map" — 196 词，约 18 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "GCN \citep{kipf2017gcn}, GraphSAGE" — 354 词，约 32 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "Cold-start link prediction does not have to choose between" — 254 词，约 23 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[S.2]** [正文] Search: "Our evidence has six limits. First, our label-free" — 305 词，约 28 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[AP.6]** [附录] Search: "\textbf{Part (b).} On the product state space $\mathcal{Z}" — 178 词，约 16 个双栏行（规则：至多约 14 行）。
- 🟡 警告 **[AP.6]** [附录] Search: "For anonymous BadView-SSL, we construct 7 topological" — 176 词，约 16 个双栏行（规则：至多约 14 行）。
- 🔵 信息 **[S.2]** [正文] 75 个段落：12 个超过约 14 行，1 个少于约 3 行（按词数估算；请在 PDF 中确认）。
- 🔵 信息 **[S.2]** [附录] 16 个段落：2 个超过约 14 行，0 个少于约 3 行（按词数估算；请在 PDF 中确认）。

### 语言

- 🟡 警告 **[L.4]** Search: "Platonic Graph Alignment ( PGJ ), our label-free structural" — 60 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "With the calibrated structure and text scores held fixed," — 60 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Second, the gate carries over to some other structural" — 67 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Second, the gate carries over to some other structural" — 一个句子中有 0 个 "which"、4 个 "and"。
- 🟡 警告 **[L.4]** Search: "Third, with the gate, PGJ beats text cosine on all 16" — 64 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Label-free structure is not the strongest input to the" — 一个句子中有 0 个 "which"、4 个 "and"。
- 🟡 警告 **[L.4]** Search: "Label-free Mutual-10NN alignment (the average fraction of" — 60 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "On heterophilic WebKB, GCV-Ridge-Polar alignment with" — 80 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Signed recovery via MATH : The predictor-equipped objective" — 48 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Across an 800-node 4-block cyclic stochastic block model" — 112 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Across an 800-node 4-block cyclic stochastic block model" — 一个句子中有 0 个 "which"、5 个 "and"。
- 🟡 警告 **[L.4]** Search: "Sections 1 and 1 describe how the structural embeddings and" — 57 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Sections 1 and 1 describe how the structural embeddings and" — 一个句子中有 0 个 "which"、4 个 "and"。
- 🟡 警告 **[L.4]** Search: "We combine calibrated structural and full-dimensional" — 52 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "For a batch MATH , SIGReg projects MATH onto MATH random" — 59 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "On MATH non-isolated observed anchor nodes MATH , let MATH" — 一个句子中有 0 个 "which"、4 个 "and"。
- 🟡 警告 **[L.4]** Search: "We solve anchor ridge regression MATH select MATH by grid" — 64 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "For an unseen zero-edge node MATH , we compute MATH and" — 74 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Baselines include raw text cosine, Sup-MLP-Link (a 2-layer" — 60 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Baselines include raw text cosine, Sup-MLP-Link (a 2-layer" — 一个句子中有 0 个 "which"、4 个 "and"。
- 🟡 警告 **[L.4]** Search: "In the extended 20-pair sweep, run with the earlier aligner" — 46 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Table 1 adds a stronger supervised baseline: one MLP tower" — 49 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Most of PGJ 's gain over text-only baselines therefore" — 47 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "When each new node ranks every observed node, the gate" — 59 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "The gate does not get there by filling the top of the list" — 58 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Within each degree bucket, the structure weight that best" — 53 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Within each degree bucket, the structure weight that best" — 一个句子中有 0 个 "which"、4 个 "and"。
- 🟡 警告 **[L.4]** Search: "With random negatives, PGJ beats DEAL on Cora and PubMed" — 57 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "With random negatives, PGJ beats DEAL on Cora and PubMed" — 一个句子中有 0 个 "which"、5 个 "and"。
- 🟡 警告 **[L.4]** Search: "The gain comes from the gate rather than from adding text:" — 62 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "On its own, LEAP scores below text cosine on Cora, CiteSeer" — 48 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Against LEAP plus a constant weight it wins in 2 of 10" — 49 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Against LEAP plus a constant weight it wins in 2 of 10" — 一个句子中有 0 个 "which"、5 个 "and"。
- 🟡 警告 **[L.4]** Search: "With the grid of Table 1 , validation chooses MATH , the" — 54 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "On PubMed and BookHis the tower takes 34\,s and 129\,s," — 一个句子中有 1 个 "which"、5 个 "and"。
- 🟡 警告 **[L.4]** Search: "LEAP is the most expensive method we run: its selected" — 49 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Standardizing the fused score within each degree bucket on" — 68 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Across all 60 combinations of dataset, text encoder, and" — 52 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Across all 60 combinations of dataset, text encoder, and" — 一个句子中有 0 个 "which"、4 个 "and"。
- 🟡 警告 **[L.4]** Search: "Combining closed-form GCV-Ridge-Polar alignment, symmetric" — 49 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Comparing structure-only scores, the current pipeline" — 81 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "On 24.5k-node Amazon-ratings, where raw FastText word" — 54 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "MATH scores within 0.003 MRR of the top 64 principal" — 49 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "We find a tuned two-tower text model to be a strong" — 62 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "On Roman-empire (22,662 nodes, homophily 0.047), nodes are" — 55 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "First, our fully matched control (Table 1 ) shows that" — 58 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "First, our label-free structure is not the strongest input" — 66 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "First, our label-free structure is not the strongest input" — 一个句子中有 0 个 "which"、4 个 "and"。
- 🟡 警告 **[L.4]** Search: "These boundaries point to three open directions:" — 91 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "Training runs for 120 epochs on Cora, CiteSeer, and WikiCS" — 68 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "For GCV-Ridge-Polar Stiefel alignment, we evaluate 49" — 64 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "In the matched control (Table 1 ), all six cells use one" — 68 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "For unpaired alignment ( MATH ), we cluster unlabeled" — 53 词的句子；考虑拆分。
- 🟡 警告 **[L.4]** Search: "LEAP is z-scored on random validation pairs before fusion," — 49 词的句子；考虑拆分。
- 🟡 警告 **[L.9]** 有 31 个首字母大写的术语在首次出现处附近没有 "(ABBR)" 定义或引用（许多是名称而非缩写；请审稿人确认）："DEAL"（首次出现："of different degrees against each other. On random node"）；"LEAP"（首次出现："lits the gate also improves a supervised two-tower model"）；"JEPA"（首次出现："121116361+peterphitran@users.noreply.github.com Machine"）；"PageRank"（首次出现："n (GCV) and no manual whitening switches. The structural"）；"MRR"（首次出现："all five graphs, for both of our encoders and also with"）；"MLP"（首次出现："of 10 and loses in 4. Third, with the gate, PGJ beats text"）；"SSL"（首次出现："n 4. Third, with the gate, PGJ beats text cosine on all 16"）；"CiteSeer"（首次出现："structure is not the strongest input to the gate, however:"）；"PubMed"（首次出现："cosine on every Cora and CiteSeer row, and with the same"）；"WikiCS"（首次出现："n every Cora and CiteSeer row, and with the same gate the"）；"BookHis"（首次出现："a and CiteSeer row, and with the same gate the two-tower"）；"WebKB"（首次出现："from its anonymous input features, and that view design"）；"GCV-Ridge-Polar"（首次出现："ts anonymous input features, and that view design alone has"）；"BadView-SSL"（首次出现："of the product model: it treats the nuisance as independent"）；"ROC-AUC"（首次出现："( MATH to MATH ): text cosine scores below random (0.393"）；"SIGReg-JEPA"（首次出现："it a symmetric ridge structural link operator MATH strictly"）；"SIGReg"（首次出现："score. (a) A topology-only structural encoder (a good-view"）；"MSE"（首次出现："of the aligned score against the structural oracle"）；"FastText"（首次出现："procrustes assumes isotropic text covariance and sufficient"）；"RoBERTa"（首次出现："/ 0.564 \\ WikiCS & OpenAI emb-3 & 0.326 & 0.388 & 0.045 &"）；"SBERT"（首次出现："ew-SSL) on every row, and each fused variant alone also"）；"LLM2Vec"（首次出现："e & Sup-MLP & BadView-SSL & SIGReg (structure) & SIGReg"）；"OpenAI"（首次出现："ture / fused) \\ WikiCS & LLM2Vec & 0.319 & 0.395 & 0.041 &"）；"BERT"（首次出现："w-SSL) on every row, and each fused variant alone also"）；"InfoNCE"（首次出现："ves; Hits@10 / ROC-AUC in parentheses). One MLP tower over"）；"BCE"（首次出现："0 / ROC-AUC in parentheses). One MLP tower over frozen text"）；"PPR-walk"（首次出现："g takes 125\,s on average because each epoch passes over"）；"EmbTable"（首次出现："-node SIGReg for good views, and the post-training"）；"GoodView"（首次出现："AnonGCN + BadView (original BadView-SSL) & 0.035 MATH 0.004"）；"EmbGCN"（首次出现："04 & 0.674 & 0.056 MATH 0.005 & 0.778 \\ AnonGCN + GoodView"）；"BadView"（首次出现："of the product model: it treats the nuisance as independent"）。
- 🔵 信息 **[L.3]** 系统词典中没有的词（多数是技术词汇；请检查是否有拼写错误）：autoencoder (1), automate (1), baseline (8), baselines (9), benchmarks (3), bilevel (5), checkpoint (2), checkpoints (1), clearest (1), closest (4), coordinate (1), coordinates (1), decoupled (1), decouples (1), densest (3), eigenspace (4), emb (6), endpoint (5), endpoint's (2), endpoints (4), equivariance (2), galilai-group (1), held (5), held-out (2), hyperlinks (1), initialization (3), keywords (2), largest (10), longest (1), mini-batch (1), multi-hop (1), multi-relational (1), multilayer (1), perceptron (1), platonic-jepa-wiki-bert-l (1), pre-polar (1), reimplement (1), row-orthonormal (2), row-orthonormality (1), smallest (1), standalone (1), strongest (3), subgraph (1), transductive (1), weakest (1)。
- 🔵 信息 **[L.4]** 文中有 21 个 "which"、43 个 "that"；有 42 个句子超过 45 词。
- 🔵 信息 **[L.7]** 文中有 4 处使用 "was"/"were"（有些没问题，例如描述过去的选择）；请审稿人检查时态。
- 🟢 通过 **[L.1]** 没有发现常见的冗长短语。
- 🟢 通过 **[L.2]** 没有清单中的自夸词。
- 🟢 通过 **[L.6]** 没有清单中的 AI 味词汇。
- 🟢 通过 **[L.3]** 没有重复词（正文和图注）。
- 🟢 通过 **[L.5]** 没有未加引用的"普遍认为"类论断。
- 🟢 通过 **[L.7]** 在相关工作之外没有发现 "We + 过去时动词"。
- 🟢 通过 **[L.8]** 没有缩略形式（正文和图注）。
- 🟢 通过 **[L.10]** 0 处 "e.g." 和 0 处 "i.e."；0 处斜体（F.1 一致性：要么全用要么全不用）。

### 格式

- 🟡 警告 **[F.1]** "cold-start"（20 次）和 "cold start"（1 次）同时出现；例如 search: "akes structure useful in cold start. A structural score for"。（名词前的连字符复合形容词和开放式名词形式都可能正确。）
- 🟡 警告 **[F.1]** "message-passing"（1 次）和 "message passing"（2 次）同时出现；例如 search: "e test of views: without message passing, two corruptions of the"。（名词前的连字符复合形容词和开放式名词形式都可能正确。）
- 🟡 警告 **[F.1]** "closed-form"（8 次）和 "closed form"（2 次）同时出现；例如 search: "criterion , evaluated in closed form at each candidate penalt"。（名词前的连字符复合形容词和开放式名词形式都可能正确。）
- 🟡 警告 **[F.1]** "bad-view"（12 次）和 "bad view"（1 次）同时出现；例如 search: "ge passing, so under the bad view only feature masking cor"。（名词前的连字符复合形容词和开放式名词形式都可能正确。）
- 🟡 警告 **[F.3]** 正文中有 14 处 \textbf："(a)"; "(b)"; "Identity-predictor collapse:"; "Signed recovery via $P_S$:"; "Rotational equivariance:"; "Stage 1 (topology-only encoder):"; "Stage 2 (GCV-Ridge-Polar map):"; "Stage 3 (calibration):"; "Cold-start inference ($v \in"; "Part (a)."; "Part (b)."; "Part 1."; "Part 2."; "Part 3."。
- 🟡 警告 **[F.4]** Search: "s Text-Attributed Graphs from : Cora (2,708 nodes, 5,278" — 冒号之后使用了大写。
- 🟡 警告 **[F.4]** 表头在普通词上使用了大写首字母（规则：除专有名词外一律小写）：tab10_gate_ablation.tex（8 个单元格）、tab11_webkb_signed.tex（3 个）、tab12_deal.tex（6 个）、tab13_gate_candidates.tex（10 个）、tab14_leap.tex（6 个）、tab15_chrono_arxiv.tex（4 个）、tab1_main.tex（2 个）、tab2_heterophilic.tex（1 个）、tab3_cross_graph.tex（9 个）、tab4_badview_factorial.tex（3 个）、tab5_v2_ablation.tex（2 个）、tab6_two_tower.tex（7 个）、tab7_cost.tex（1 个）、tab8_degree_breakdown.tex（3 个）、tab9_degree_matched.tex（4 个）。
- 🟡 警告 **[F.6]** 正文中有 4 位及以上小数的数字：['0.0005']。
- 🟡 警告 **[F.7]** 正文：233 个普通小数，6 个数学模式中的无符号数（$0$、$0.05$、$0.065$、$0.819$、$0.991$、$1$），21 个数学模式中的带符号数（需要用于显示负号）。
- 🔵 信息 **[F.2]** Search: "Theorems~\ref{thm:align}--\ref{thm:heterophily} on" — 正文中有破折号 "--"。
- 🔵 信息 **[F.2]** Search: "{obs}}$ plus the Kullback--Leibler (KL) term divided" — 正文中有破折号 "--"。
- 🔵 信息 **[F.5]** \paragraph 使用 ICML 样式默认值；若会议允许，指南建议使用 \renewcommand{\paragraph}[1]{\vspace{1.25mm}\noindent\textbf{#1}}。
- 🟢 通过 **[F.2]** 正文和图注中有 2 处破折号（规则：不超过两三处）；表格单元格中另有 32 处（空单元格标记和范围）。
- 🟢 通过 **[F.6]** 没有小数位多于一位的百分数。

### 引用

- 🟡 警告 **[C.3]** 51 条 bib 条目，引用了 50 个不同的 key（经验规则：60 条以上）。
- 🟡 警告 **[P.4]** 从未被引用的 bib 条目（它们不会被印出，但会使源码杂乱）：['yu2015daviskahan']。
- 🟡 警告 **[C.5]** Search: "t-Embedding Predictive Architectures (JEPAs)" — \citep 之后紧跟动词；如果引用是主语，请使用 \citet（若主语是前面的名词则没问题）。
- 🔵 信息 **[C.4]** "Introduction"：约 1084 词中有 13 个引用命令（每千词 12.0 个）。
- 🔵 信息 **[C.4]** "Theoretical Analysis"：约 844 词中有 1 个引用命令（每千词 1.2 个）。
- 🔵 信息 **[C.4]** "Method"：约 971 词中有 4 个引用命令（每千词 4.1 个）。
- 🔵 信息 **[C.4]** "Empirical Studies"：约 4644 词中有 17 个引用命令（每千词 3.7 个）。
- 🔵 信息 **[C.4]** "Related Work"：约 626 词中有 30 个引用命令（每千词 47.9 个）。
- 🔵 信息 **[C.4]** "Conclusion and Discussion"：约 814 词中有 0 个引用命令（每千词 0.0 个）。
- 🔵 信息 **[C.4]** "Complete Proofs of Theorems 1, 2, and 3"：约 716 词中有 1 个引用命令（每千词 1.4 个）。
- 🔵 信息 **[C.4]** "Implementation Details and"：约 745 词中有 2 个引用命令（每千词 2.7 个）。
- 🔵 信息 **[C.4]** "Alignment-Regularizer Ablation"：约 239 词中有 0 个引用命令（每千词 0.0 个）。
- 🟢 通过 **[C.7]** 没有重复的 key 或标题。
- 🟢 通过 **[C.9]** 多 key 引用按时间顺序排列。
- 🟢 通过 **[C.8]** 每个引用之前都有空格。

### 参考文献

- 🟡 警告 **[C.6]** Search: "balestriero2026prh" — 使用了 eprint/archivePrefix 字段；请改用 journal = {arXiv preprint arXiv:XXXX}。
- 🟡 警告 **[C.6]** Search: "balestriero2026platonicreasoning" — 使用了 eprint/archivePrefix 字段；请改用 journal = {arXiv preprint arXiv:XXXX}。
- 🟡 警告 **[C.6]** Search: "lecun2022path" — 使用了 eprint/archivePrefix 字段；请改用 journal = {arXiv preprint arXiv:XXXX}。
- 🟡 警告 **[C.6]** Search: "liu2019roberta" — 使用了 eprint/archivePrefix 字段；请改用 journal = {arXiv preprint arXiv:XXXX}。
- 🟡 警告 **[C.6]** Search: "mernyei2020wikics" — 使用了 eprint/archivePrefix 字段；请改用 journal = {arXiv preprint arXiv:XXXX}。
- 🟡 警告 **[C.6]** Search: "li2023evaluating" — booktitle "NeurIPS Datasets and Benchmarks Track"；请使用简短的会议名称（例如 ICML）。
- 🟡 警告 **[C.6]** Search: "samy2025leap" — 使用了 eprint/archivePrefix 字段；请改用 journal = {arXiv preprint arXiv:XXXX}。
- 🟡 警告 **[SUB.3]** references.bib 中有 24 行注释（例如 search: "%"）；上传 arXiv 前请删除。
- 🔵 信息 **[C.6]** 有 5 条 arXiv 条目；阶段 5 会检查每条是否已有正式发表版本：['balestriero2026prh', 'balestriero2026platonicreasoning', 'liu2019roberta', 'mernyei2020wikics', 'samy2025leap']。
- 🟢 通过 **[C.10]** 引用颜色 #0071BC（柔和）。

### 附录

- 🟡 警告 **[AP.8]** Search: "\appendix" — 指南建议以 \section*{\Large Appendix} 开头。
- 🟢 通过 **[AP.4]** 全部 37 个引用目标都存在，包括附录目标 ['app:ablation', 'app:details', 'app:leap', 'app:proofs']。
- 🟢 通过 **[AP.7]** 附录约 1.9 页（约 1700 词）；不足 5 页，不需要目录。

### 项目

- 🟡 警告 **[P.2]** 15 个表格位于 tables/*.tex 中，并通过 \input 引入；指南倾向于把即使很长的表格也放在 main.tex 中（它们由脚本生成，这是分开存放的理由）。
- 🟡 警告 **[P.3]** 已定义 \method 宏；在 \begin{document} 之后，字面量 "PGJ" 仍出现 3 次（例如 search: "e closed-form orthogonal map (PGJ). With the gate, PG"）。
- 🔵 信息 **[P.4]** figs/ 中有 5 个 PNG 预览图与 PDF 放在一起且未被引入：['fig0_teaser.png', 'fig1_alignment_law.png', 'fig2_theory_verification.png', 'fig3_anchor_scaling.png', 'fig4_main_comparison.png']；上传 Overleaf 时请不要带上它们。
- 🔵 信息 **[LLM.2]** 请查看 ICML 2026 关于在写作中使用 LLM 的政策，以及是否要求披露。
- 🟢 通过 **[P.2]** 根目录的 .tex 文件：['main.tex']。
- 🟢 通过 **[SUB.3]** main.tex 中没有注释（\resizebox{...}{% 之后的行尾 % 是续行符，不是注释）。

### 图和表

- 🟡 警告 **[FG-Layout-Distance]** tab:heterophilic：浮动体与其首次引用之间隔了约 3864 词的正文（半个双栏页约 500 词）；请在 PDF 中检查位置。
- 🟡 警告 **[FG-Layout-Distance]** tab:alignment_ablation：浮动体与其首次引用之间隔了约 7781 词的正文（半个双栏页约 500 词）；请在 PDF 中检查位置。
- 🔵 信息 **[FG-Font]** figs/fig4_main_comparison.pdf：文字使用 ['Arial-ItalicMT', 'ArialMT']；数学符号使用 ['STIXGeneral-Regular']（衬线数学字形属正常；请检查它们与文字在视觉上是否协调）。
- 🔵 信息 **[FG-Table-Spacing]** tab10_gate_ablation.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab10_gate_ablation.tex：21 个加粗单元格；有多个加粗的列：[5, 6, 11]；有多个加粗的行：10。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Spacing]** tab11_webkb_signed.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab11_webkb_signed.tex：没有加粗单元格。
- 🔵 信息 **[FG-Table-Spacing]** tab12_deal.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab12_deal.tex：10 个加粗单元格；有多个加粗的列：[4, 10]；有多个加粗的行：5。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Spacing]** tab13_gate_candidates.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab13_gate_candidates.tex：没有加粗单元格。
- 🔵 信息 **[FG-Table-Spacing]** tab14_leap.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab14_leap.tex：10 个加粗单元格；有多个加粗的列：[7, 13, 6, 14]；有多个加粗的行：5。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Spacing]** tab15_chrono_arxiv.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab15_chrono_arxiv.tex：4 个加粗单元格；没有多个加粗的列；有多个加粗的行：1。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Bold]** tab1_main.tex：20 个加粗单元格；有多个加粗的列：[7, 6]；有多个加粗的行：2。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Bold]** tab2_heterophilic.tex：8 个加粗单元格；有多个加粗的列：[3, 2]；有多个加粗的行：1。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Spacing]** tab3_cross_graph.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab3_cross_graph.tex：6 个加粗单元格；有多个加粗的列：[2, 3]；有多个加粗的行：0。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Spacing]** tab4_badview_factorial.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab4_badview_factorial.tex：4 个加粗单元格；没有多个加粗的列；有多个加粗的行：1。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Bold]** tab5_v2_ablation.tex：6 个加粗单元格；没有多个加粗的列；有多个加粗的行：2。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Spacing]** tab6_two_tower.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab6_two_tower.tex：8 个加粗单元格；有多个加粗的列：[8, 7, 5]；有多个加粗的行：1。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Spacing]** tab7_cost.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab7_cost.tex：没有加粗单元格。
- 🔵 信息 **[FG-Table-Spacing]** tab8_degree_breakdown.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab8_degree_breakdown.tex：28 个加粗单元格；有多个加粗的列：[2, 3, 4, 5, 6, 7, 8]；有多个加粗的行：8。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Table-Spacing]** tab9_degree_matched.tex：默认行距（未设置 \arraystretch）；请在 PDF 中检查行是否被挤压。
- 🔵 信息 **[FG-Table-Bold]** tab9_degree_matched.tex：4 个加粗单元格；有多个加粗的列：[4]；有多个加粗的行：0。审稿人会检查粗体是否标记每列或每组比较的最优值。
- 🔵 信息 **[FG-Caption-Position]** tab:main_results：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:two_tower：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:gate_ablation：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:gate_candidates：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:deal：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:leap：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:chrono：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:cost：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:degree_breakdown：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:degree_matched：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:badview_factorial：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:heterophilic：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:webkb_signed：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:cross_graph：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Position]** tab:alignment_ablation：表格图注位于表格上方。指南倾向于放在下方，但 ICML 样式指南要求表格图注在上方；请遵循会议要求。
- 🔵 信息 **[FG-Caption-Size]** 没有 \captionsetup；图注大小由 icml2026.sty 设置。请在 PDF 中检查图注看起来是否比正文小。
- 🟢 通过 **[FG-Font]** figs/fig0_teaser.pdf：字体 ['Arial-ItalicMT', 'ArialMT', 'Cmex10', 'Cmsy10']。
- 🟢 通过 **[FG-Export]** figs/fig0_teaser.pdf 是 PDF。
- 🟢 通过 **[FG-Font]** figs/fig1_alignment_law.pdf：字体 ['ArialMT', 'DejaVuSans', 'DejaVuSans-Oblique']。
- 🟢 通过 **[FG-Export]** figs/fig1_alignment_law.pdf 是 PDF。
- 🟢 通过 **[FG-Font]** figs/fig2_theory_verification.pdf：字体 ['Arial-Regular', 'DejaVuSans', 'DejaVuSans-Oblique']。
- 🟢 通过 **[FG-Export]** figs/fig2_theory_verification.pdf 是 PDF。
- 🟢 通过 **[FG-Font]** figs/fig3_anchor_scaling.pdf：字体 ['Arial-Regular', 'DejaVuSans-Oblique']。
- 🟢 通过 **[FG-Export]** figs/fig3_anchor_scaling.pdf 是 PDF。
- 🟢 通过 **[FG-Export]** figs/fig4_main_comparison.pdf 是 PDF。
- 🟢 通过 **[FG-Caption-Detail]** fig:teaser：图注 148 词。
- 🟢 通过 **[FG-Caption-Detail]** fig:theory：图注 117 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:main_results：图注 117 词。
- 🟢 通过 **[FG-Caption-Detail]** fig:main_bars：图注 128 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:two_tower：图注 126 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:gate_ablation：图注 151 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:gate_candidates：图注 150 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:deal：图注 111 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:leap：图注 156 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:chrono：图注 148 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:cost：图注 157 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:degree_breakdown：图注 103 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:degree_matched：图注 64 词。
- 🟢 通过 **[FG-Caption-Detail]** fig:alignment_law：图注 75 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:badview_factorial：图注 68 词。
- 🟢 通过 **[FG-Caption-Detail]** fig:anchors：图注 61 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:heterophilic：图注 103 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:webkb_signed：图注 90 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:cross_graph：图注 89 词。
- 🟢 通过 **[FG-Caption-Detail]** tab:alignment_ablation：图注 75 词。
- 🟢 通过 **[FG-Layout-Ref]** 20 个图和表中的 20 个都在正文中被引用。

# 第 3 阶段：LLM 逐条规则审查

## B01 — 通用原则（G.1–G.5）

范围：整个 `paper/main.tex`（摘要、各节、所有图表标题、附录）以及 `paper/tables/*.tex` 中的每一张表。下列所有数字均已再次对照表格核查。第二阶段（`phase2_results.md`）仅将 G.1–G.5 标记为"LLM"规则，没有脚本发现，因此没有可供复核的内容。

严重程度统计：🔴 5 · 🟡 31 · 🟢 8 · 🔵 6

---

### G.1 — 为读者而写；除非绝对必要，否则不引入新术语

#### 论文自创术语与名称清单

| 术语（可搜索） | 含义 | 是否必要？ |
| :-- | :-- | :-- |
| `PGJ` / `Platonic Graph Alignment (\method)` | 无标签结构得分的名称 | 一个方法名即可，但缩写有误（见下方 🔴） |
| `degree gate`, `the gate`, `degree-adaptive fusion`, `degree-adaptive rule`, `degree-adaptive weighting`, `fusion rule`, `mixing rule` | 主要贡献，$w=d/(d+\tau_0)$ | 必要，但应只用**一个**名称。目前有 6 个以上的名称 |
| `Spectral-PPR` | 免训练的编码器变体 | 必要（两种编码器之一） |
| `SIGReg-JEPA`, `Uniform-marginal neural SIGReg-JEPA`, `uniform-node SIGReg`, `uniform-node Epps-Pulley regularization` | 神经编码器 | 需要一个名称，其余三种表述不需要 |
| `symmetric bilevel SIGReg + $P^\star(Z)$`, `Bilevel + $P^\star$`, `neural bilevel predictor JEPA` | 异配性变体 | 仅用于第 2 节和 §4.8。一个名称即可 |
| `GCV-Ridge-Polar`（16 处使用） | 对齐估计器 | 临界。"the ridge-then-polar map"读起来更容易，但该名称使用一致 |
| `BadView-SSL`, `Sup-MLP-Link` / `Sup-MLP`, `GraphSAGE-ColdStart`, `Text-kNN-Struct` | 基线标签 | 作为表格标签可接受。`Sup-MLP` 与 `Sup-MLP-Link` 不一致 |
| `AnonGCN`, `EmbGCN`, `EmbTable`, `GoodView`, `BadView` | 表 4 的单元格 | 正文和表 4 标题中均从未定义 |
| `AutoShrink (hard PCA cap)` | 表 5 的行 | 仅出现在表中，正文从未提及。删去，保留"hard PCA cap" |
| `Mutual-10NN alignment` | 诊断指标 | 必要，且在首次使用处已定义（🟢） |
| `alignment-law sweep` | 图 1 标题 | 不必要（该节标题为"Choosing a Text Encoder…"） |
| `world-explained fraction $\rho$` | 图 2 的指标 | 从未定义 |
| `Cross-Graph Hub Transfer` | §4.9 标题 | "Hub"从未解释，且该实验针对的是新节点到新节点的链接，而非枢纽节点 |
| `cross-degree calibration` | 对门控的解释 | 作为描述性短语可接受 |
| `zero-toggle`, `whitening toggles`, `dataset-specific switch` | "不按数据集选择白化方式"的行话 | 不必要 |
| `earlier, unregularized version of the pipeline`, `earlier aligner`, `Signed + $P_S$, earlier` | 作者自己先前的流程 | 不必要（见下方 🟡） |
| `Platonic-Wiki-BERT`, `OpenAI emb-3` | 外部编码器的简称 | 可接受。前者在附录 B 中已定义 |

#### 发现

- 🔴 **G.1** `Platonic Graph Alignment (\method)`（第 78 行）以及算法标题 `Platonic Graph Alignment (\method)`（第 223 行），其中 `\newcommand{\method}{PGJ\xspace}`（第 35 行）。缩写 PGJ 与其全称不符："Platonic Graph Alignment"应缩写为 PGA。读者会试图解读其中的"J"（大概指 JEPA，但 Spectral-PPR 并不是 JEPA）。**修改建议：**要么重命名方法使缩写与全称一致（例如，若本意如此则用"Platonic Graph JEPA"），要么修改宏使其与"Platonic Graph Alignment"一致。
- 🟡 **G.1** 主要贡献有许多名称：`degree gate`（13 次）、`the gate`（43 次）、`degree-adaptive fusion`（14 次）、`fusion rule`（9 次）、`degree-adaptive rule`、`Degree-adaptive weighting helps the tower`、`the mixing rule, our main contribution`。摘要仅称其为 `this degree gate`，引言从未给它命名（"Our answer is a degree-adaptive fusion rule…"，随后是 `First, the degree gate itself matters.`）。**修改建议：**在引言中定义一次名称（"we call this rule the *degree gate*"），此后只使用该名称。"degree-adaptive fusion"仅用于标题，或完全不用。
- 🟡 **G.1** 作者的开发历史随处可见：`an earlier, unregularized version of the pipeline`（摘要级的引言第 91 行、第 257、366、511 行）、`run with the earlier aligner`（第 263、330、334 行）、`Signed + $P_S$, earlier (structure)`（表 2）、`$^{\dagger}$Platonic-Wiki-BERT negative-control rows use the earlier, unregularized aligner`（表 1）。读者必须同时记住两套流程，而其中一套只存在于作者的历史中。**修改建议：**用当前流程重跑这些行，或将旧流程作为一个具名的消融基线（例如"Procrustes-only"）只在一处定义。
- 🟡 **G.1** `\paragraph{Regularized Spectral-PPR oracle.}`（第 190 行）。定理 2 用"structural oracle"指代能看到未见节点的边的评分器。Spectral-PPR 不是 oracle。**修改建议：**改题为"Regularized Spectral-PPR."
- 🟡 **G.1** `world-explained fraction $\rho$`（图 2 标题，第 160 行；正文第 164 行）被使用但从未定义。**修改建议：**用一个从句定义它，或把定义放入附录并引用。
- 🟡 **G.1** `the EmbTable + GoodView cell reproduces`（第 342 行）：`AnonGCN`、`EmbGCN` 和 `EmbTable` 在正文和表 4 标题中均未定义。**修改建议：**在表 4 标题中加入"AnonGCN: 2-layer GCN over 7 anonymous features; EmbGCN: the same GCN over learnable per-node embeddings; EmbTable: per-node embeddings without message passing."
- 🟡 **G.1** `\subsection{Cross-Graph Hub Transfer}`（第 370 行）：该节中没有出现"hub"。**修改建议：**"Cross-Graph Transfer."
- 🟡 **G.1** `alignment-law sweep`（图 1 标题，第 330 行）、`AutoShrink (hard PCA cap)`（表 5）、`zero-toggle GCV-Ridge-Polar`（第 368 行）、`zero manual whitening toggles`（表 5 标题，第 509 行）：这些名称读者根本不需要。**修改建议：**分别改为"the sweep of Section 4.5"、"hard PCA cap"和"with no per-dataset whitening choice"。
- 🟡 **G.1** `Sup-MLP-Link`（正文，6 次）与 `Sup-MLP`（表 1 表头和标题，3 次）。**修改建议：**统一使用一个标签。
- 🟢 **G.1** `Label-free Mutual-10NN alignment (the average fraction of shared top-10 nearest neighbors between topology and text spaces)` 在首次使用处已定义。好视图/坏视图在首次使用处已定义（第 76 行）。
- 🔵 **G.1** 若只计读者为理解主要结果必须记住的名称，论文约有 8 个：the gate、PGJ、Spectral-PPR、SIGReg-JEPA、GCV-Ridge-Polar、BadView-SSL、Mutual-10NN 和 bilevel $P^\star$。指南指出，大多数好论文只有一个。the gate 和 PGJ 是两个必不可少的。其余的可以用描述代替命名，或只限于使用它们的那一节。

---

### G.2 — 明确、简洁地陈述最重要的贡献，并重复强调

- 🟢 **G.2** 主要贡献被明确陈述并重复：引言（`Our answer is a degree-adaptive fusion rule that gives the structural score the weight $w = d/(d+\tau_0)$`）、概览图标题（`The gate is the paper's main contribution`）、方法概述（`Section~\ref{sec:fusion} describes the mixing rule, our main contribution`）和结论（`Our controls locate the gain in the gate.`）。标题与之一致。
- 🟡 **G.2** 摘要从未说明哪一项是主要贡献。它从门控（`We study a one-parameter rule…`）转到 PGJ（`As a label-free structural score, we map…`），再转到理论（`We also bound cold-start score error…`），没有排序。**修改建议：**加一句话，例如"Our main contribution is this gate; we also give a label-free structural score for it (PGJ) and a bound on its error."
- 🟡 **G.2** 引言的贡献陈述无法在 2–3 句话内读完。`Experiments across 285 synthetic worlds and five Text-Attributed Graphs (TAGs) support three main findings.`（第 87 行）开启了一个 333 词、约含 25 个数字的段落。随后还有两个发现段落（第 89 和 91 行）。第二个段落列出了另外五项结果（Mutual-10NN、视图控制、WebKB、锚点和跨图迁移），其中之一（迁移）论文自己称为负面结果。**修改建议：**在第 74 行的段落末尾加一段 2–3 句的总结（门控；它在何种条件下有帮助；PGJ 作为其一个无标签输入）。把第 87 行的数字精简到关键几个。将第 91 行的大部分内容移到实验一节。
- 🟡 **G.2** 摘要和引言把理论当作一项贡献（`Under a latent-position graphon model, we prove that cross-modal misalignment bounds cold-start link-score error…`，第 78 行），但它与主要贡献无关。局限性一节说它 `does not derive the degree gate`。**修改建议：**在引言中说明理论支撑的是 PGJ 结构得分，而不是门控。

---

### G.3 — 有真实冲突的故事，并由工作加以解决

- 🟢 **G.3** 存在一个冲突，且门控解决了它：GNN 在 `vanish when a query node has degree zero`，而纯文本打分 `ignores the multi-hop topology around the existing node on the other end of a candidate link`。摘要简洁地表达了同一点（`Yet the existing node at the other end of a candidate link often has many edges.`）。
- 🟡 **G.3** 动机部分所设定的矛盾并非证据所解决的矛盾。引言以可靠性来论证门控：`what its neighborhood says is more reliable the more edges it has`。§3.1 也是如此（`low-degree nodes carry higher structural variance`）。但 §4.3 的结论是 `We therefore read $w(d_u)$ as a degree-dependent calibration of structure against text across candidates, not as an estimate of how reliable each node's structure is.` **修改建议：**按数据所支持的方式设定冲突。固定权重在某处必然出错，因为结构在低度数时无用、在高度数时最强（表 8），所以不同度数的候选需要不同的混合。放弃按节点可靠性的表述。
- 🟡 **G.3** 绕开冲突的显而易见的办法——恒定混合权重——在动机部分从未提及。它首次出现在发现段落中作为基线。指南要求动机部分让读者感到"没有轻松的出路"。**修改建议：**在第 74 行的段落中说明，自然的修补是单一融合权重，以及为何它不可能适用于所有度数。然后门控才是解决办法。
- 🟡 **G.3** 引言还运行着第二个相互竞争的故事：第 3–4 段（第 76–78 行：柏拉图表征假说、JEPA 以及好视图与坏视图）为 PGJ 而非门控提供动机。在第 74 行的"our answer"之后，读者遇到了第二套动机。**修改建议：**把第 76–78 行缩短为"one label-free source of the structural score is…"，并把 JEPA 和好视图的背景移到方法或相关工作中。

---

### G.4 — 大部分实验支撑核心贡献

核心贡献为 (i) 门控和 (ii) 作为其无标签输入的 PGJ。

| 小节 | 词数 | 类别 |
| :-- | --: | :-- |
| 图 2 / §2 理论验证 | — | 对门控而言属旁支。支撑理论和 PGJ |
| 4.2 主要结果 | 385 | 核心（PGJ+门控对比文本和基线）。其 Platonic-Wiki-BERT 段落（第 263 行）属旁支 |
| 4.3 跨结构得分的门控（双塔、门控消融、增益来源、DEAL、LEAP、arXiv、成本） | 2,209 | 核心 |
| 4.4 度数细分 | 538 | 核心（门控背后的机制） |
| 4.5 无标签选择文本编码器 | 325 | 旁支（较早的对齐器） |
| 4.6 容量与视图控制 | 355 | 旁支（关于理论的零结果） |
| 4.7 少样本锚点扩展 | 294 | 旁支（使用不同的、更简单的对齐器） |
| 4.8 异配图 | 300 | 混合：对 $P_S$ 是核心，但门控未被隔离 |
| 4.9 跨图枢纽迁移 | 197 | 旁支（负面结果，`We do not use cross-graph transfer in \method's scores.`） |
| 附录 C 对齐消融 | — | 支撑 PGJ |

- 🟢 **G.4** 按篇幅算，实验文字的大部分属于核心：4.2–4.4 约占 4,600 词中的 3,130 词（≈68%）。门控与必要基线（恒定权重、带流行度先验的恒定权重、按度数的逻辑回归拟合）进行了对比，涵盖两类负样本以及精确度数和完整排序，并跨越另外三种评分器（双塔、DEAL、LEAP）和一个按时间顺序的划分。
- 🟡 **G.4** 每个门控对照实验都只用一种文本编码器。表 10（`SBERT, 3 seeds`）、表 13（`SBERT`）、表 12（`SBERT`）、表 14（`SBERT`），以及表 8 和 9（`SBERT, SIGReg-JEPA`）。因此"门控优于恒定权重"的论断只建立在 SBERT 之上，尽管表 1 还有其他四种编码器。**修改建议：**在表 1 中加一列固定 $w$（全部 16 行），或至少在两个图上对 LLM2Vec 和 OpenAI emb-3 运行表 10。
- 🟡 **G.4** 八个实验小节中有四个（4.5、4.6、4.7、4.9）是旁支分析，其中两个（4.5 和 4.2 的一部分）使用较早的对齐器。**修改建议：**把 4.6、4.7 和 4.9 移到附录，如有需要，正文中每个只保留一段。这样可腾出篇幅用于上述编码器通用性的证据。
- 🔵 **G.4** 没有任何实验把理论与门控联系起来。这与局限性中的陈述一致，但值得指出：理论一节占用了正文篇幅，却没有支撑主要贡献。

---

### G.5 — 不夸大；论断须附带其条件

#### 🔴 必须修改

- 🔴 **G.5** 引言，第 91 行：`one orthogonal map transfers zero-shot across disjoint graphs with up to 98.7\% retention`。§4.9 称此实验为 `a negative result`：`Raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs`，且 $Q_{\mathrm{src}}$ 与不使用边的源文本 PCA 表现相当（表 3：例如 Cora→CiteSeer 的 $Q_{\mathrm{src}}$ 为 0.409，源 PCA 为 0.408，原始文本为 0.466）。引言却把它当作成功来呈现。**修改建议：**从引言中删除，或表述为负面结果（"…keeps up to 99% of a target-fitted map's MRR but never beats raw text cosine or text PCA"）。
- 🔴 **G.5** 引言，第 74 行：`The rule works with any structural score that can compare an existing node with a text-only new node, and we find that it, rather than the structural encoder, is what makes structure useful in cold start.` (1) 论文自己的 LEAP 结果与"works with any"相矛盾：`So the gate is not a general-purpose fusion rule`（第 292 行）。(2) 表 10 显示，相对文本的大部分增益往往来自**恒定**权重下的融合，而非门控。在 WikiCS SIGReg-JEPA 的随机负样本下，文本 0.233 → 固定 $w$ 0.443 → 门控 0.456，因此门控只贡献了增益的 6%。在 BookHis 上为 25%（0.314 → 0.424 → 0.461），在 PubMed 上为 40%（0.382 → 0.436 → 0.472）。在稠密图上，没有门控结构同样有用。**修改建议：**"The rule can be applied to any structural score that compares an existing node with a text-only new node; it improves three of the four we test over a constant weight."
- 🔴 **G.5** 概览图标题，第 83 行：`The gate is the paper's main contribution: it beats a constant mixing weight on every graph we test and also improves supervised structural scores`。这仅在五个随机划分图上成立。在 arXiv 上，使用标准网格时门控输给恒定权重（第 296 行：`$-0.003$ for SIGReg-JEPA, $-0.020$ for Spectral-PPR`），即使拓宽网格后，Spectral-PPR 在精确度数候选上也与之持平。在有监督得分中，门控并未改善 LEAP（表 14 中 2 胜 4 负），在 arXiv 上也未改善双塔模型（`0.584 versus 0.586`）。**修改建议：**"…it beats a constant mixing weight on all five random-split graphs and improves two of three link-trained structural scores (two-tower and DEAL, not LEAP)."
- 🔴 **G.5** 引言，第 87 行：`but popularity alone beats gated \method with random negatives`。胜过它的得分是 `Text + degree prior`（表 15：0.675 对 0.658 和 0.603），而不是单独的流行度。没有报告仅用度数的 arXiv 得分。摘要用词正确（`a text-plus-popularity score`）。**修改建议：**"but text cosine plus a popularity prior beats gated \method with random negatives."

#### 🟡 应当修改

- 🟡 **G.5** 有几处论断把增益归因于门控或对结构的信任程度，这与上述表 10 的数字相悖。结论：`The structural score matters less than how much it is trusted` 和 `Our controls locate the gain in the gate.` 相关工作：`so we attribute most of our gain to the fusion rule rather than to the structural encoder`。图 4 标题：`so the gain comes from the fusion rule`。在 WikiCS 和 BookHis 上，以恒定权重融合就带来了相对文本的大部分增益。**修改建议：**区分两种论断。把结构与文本融合带来了相对文本的大部分增益，而门控在最佳恒定权重之上增加 0.006–0.057 MRR。删去"matters less than how much it is trusted."
- 🟡 **G.5** 引言，第 87 行：`with the same gate the two-tower model and DEAL score higher than \method on PubMed, WikiCS and BookHis`，以及摘要：`Link-supervised structure scores higher there`。在 WikiCS LLM2Vec 上，融合的 Spectral-PPR 胜过带门控的双塔（表 6：0.564 对 0.557；§4.3 自己也说 `Fused Spectral-PPR has the best MRR on three of the seven rows (… WikiCS LLM2Vec)`）。在 WikiCS 的度数匹配负样本下，DEAL+门控与 Spectral-PPR 持平（0.598 对 0.599）。**修改建议：**"…score higher than \method on PubMed and BookHis, and on WikiCS except for Spectral-PPR with LLM2Vec."
- 🟡 **G.5** 相关工作，第 379 行：`it comes within 0.014 MRR of our fused structural scores on Cora and CiteSeer and beats them on PubMed, WikiCS and BookHis`。相对于 Cora 上融合的 Spectral-PPR，差距是 0.018（0.402 对 0.384），并且双塔在 WikiCS LLM2Vec 上并未胜过 Spectral-PPR。**修改建议：**"of fused SIGReg-JEPA"，正如局限性一节和图 4 标题已经说明的那样。
- 🟡 **G.5** 摘要：`its training-free spectral variant trains 4 to 20 times faster than a tuned two-tower model on the three larger graphs`，在引言（第 87 行）中重复。论文还运行了 arXiv，它是最大的图（369k 条观测边），而在那里 Spectral-PPR 只快 1.8×（表 7：38.9 s 对 69.9 s）。"The three larger graphs"读起来像是包含它。**修改建议：**"on PubMed, WikiCS and BookHis (1.8× on arXiv)"。
- 🟡 **G.5** 摘要：`this degree gate beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives and when each new node ranks all observed nodes`。这句话背后的每个结果都使用 SBERT（见 G.4）。**修改建议：**加上"(SBERT text)"，或扩充证据。
- 🟡 **G.5** 摘要：`the gate also improves a supervised two-tower model and DEAL over their best constant weight`。对 DEAL 而言，10 次中是 8 胜 2 平；对双塔模型，没有报告置信区间（3 个种子上的增益为 0.007–0.047）。**修改建议：**"…improves the two-tower model on all seven rows and DEAL in 8 of 10 cases (2 ties)"。
- 🟡 **G.5** 摘要：`PGJ beats text cosine on all 16 configurations and LEAP on all five graphs`。LEAP 是作者自己的移植，训练流程有所改动（`we train its connector`），并且 `On PubMed, WikiCS and BookHis LEAP's selected epoch is within 1{,}000 of the cap on most seeds`（表 14 标题），所以它可能训练不足。**修改建议：**"…and our port of LEAP on all five graphs"，并在 LEAP 段落中重复 epoch 上限的说明。
- 🟡 **G.5** 结论：`The gate also improves a supervised two-tower model over its best constant weight, and does the same for DEAL on every graph with random negatives` 位于 arXiv 一句之前，且没有提到在 arXiv 上双塔模型是输的（0.584 对 0.586）。另外，`Under chronological arrival on ogbn-arxiv the gate still beats one constant weight` 遗漏了这只在拓宽 $\tau_0$ 网格之后才成立，以及 Spectral-PPR 在精确度数候选上持平。**修改建议：**像摘要那样，在第一句加上"on random splits"，在第二句加上"once $\tau_0$ may exceed 20"。
- 🟡 **G.5** 引言，第 91 行：`view design alone has no consistent effect on real graphs`，以及相关工作：`where we find no consistent effect on real graphs`。该对照只覆盖两个图（Cora 和 WikiCS）、一种编码器（SBERT）和一种训练设置，且效应会随初始化尺度翻转（第 346 行）。**修改建议：**"on Cora and WikiCS under one training setting"。
- 🟡 **G.5** 引言，第 91 行：`GCV-Ridge-Polar alignment with degree-adaptive fusion lifts MRR by 39\% to 69\% over the structure-only scores of an earlier, unregularized version of the pipeline`。这一头条数字把融合得分与仅结构得分作比较，而融合后的 WebKB 得分在 5 个种子上的标准差为 0.083–0.110（表 2）。同口径的增益是 19–34%。**修改建议：**以同口径数字开头，或从引言中删去与较早流程的比较。
- 🟡 **G.5** 引言，第 91 行：`correlates with structure-only zero-edge MRR (Pearson $r = 0.926$ …) and, within every graph and good-view structural encoder, ranks the best text encoder first in sample`。它遗漏了：该扫描使用的是较早的对齐器；图内相关性在 PubMed（−0.175）和 BookHis（0.065）上不存在；PubMed 和 BookHis 分别只有 3 个和 2 个候选编码器。**修改建议：**加上"(with the earlier aligner)"和"with two to five candidate encoders per graph"。
- 🟡 **G.5** §3.1，第 174 行：`observed structural vectors $s_u$ have low variance` 和 `low-degree nodes carry higher structural variance`。没有任何测量支持这两种说法，而且 §4.3 否定了可靠性的解读。**修改建议：**报告各度数分桶的方差，或删去这两个从句。
- 🟡 **G.5** 相关工作，第 379 行：`a single global orthogonal map $Q$ backed by spectral error bounds`。局限性一节说理论 `does not cover the rectangular ridge-then-polar estimator we deploy`。**修改建议：**"motivated by spectral error bounds for whitened population encoders"。
- 🟡 **G.5** 相关工作，JEPA 段落，第 388 行：`on its own it trails text cosine on sparse citation graphs`。在 PubMed 上，仅结构的 SIGReg-JEPA 在 LLM2Vec（0.402 对 0.314）和 RoBERTa（0.391 对 0.377）上胜过文本余弦（表 1），而 §3.1 把 PubMed 归入稀疏引文图。**修改建议：**"on Cora and CiteSeer"（与引言一致）。
- 🟡 **G.5** §4.8，第 368 行：`raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)`。表 5 给出 Amazon 上的 `Unwhitened Stiefel` 为 0.169，增益为 42.6%。**修改建议：**使正文与表一致，或说明每个数字来自哪次运行。

#### 🟢 已检查并成立

- 🟢 **G.5** 根据表格重新计算，这些计数全部吻合。PGJ 融合在 16/16 个公开行上胜过文本余弦（表 1）。门控在 7/7 行上胜过双塔的固定 $w$（表 6）。对于 LEAP，门控为 2 胜、4 平、4 负（表 14 的 $^{+/-}$ 标记）。在匹配负样本下，门控对固定 $w$ + 先验为 6 胜 4 平（表 10）。DEAL+门控在 20 次比较中有 17+3 次胜过或持平两个 PGJ 变体（表 12）。Spectral-PPR 在全部六个图上比 LEAP 快 43–59×（表 7）。SIGReg-JEPA 在 14/16 个仅结构行和 8/16 个融合行上 ≥ Spectral-PPR（表 1）。门控对固定权重的增益范围为 0.006–0.057（表 10 和 13）。
- 🟢 **G.5** 负面结果被如实报告：`We do not claim that the JEPA structural encoder outperforms supervised link learning.`、`So the gate is not a general-purpose fusion rule`、`label-free training as such is not cheaper than link-supervised training on the largest graph`，以及整个 §4.9。
- 🟢 **G.5** 理论论断带有其条件：`It is not a ranking guarantee.`（第 129 行）、`Theorem~\ref{thm:coldstart}(b) is likewise a property of the product model`、`This symmetrized batch ridge solution is a heuristic`，以及 `we do not prove a bound connecting the two`（附录 A）。
- 🟢 **G.5** 局限性段落涵盖了主要边界：无标签结构不是最强的输入、LEAP、逐候选混合权重、数据领域、单一按时间顺序的划分、仅对 PGJ 做全候选排序、样本内编码器选择、理论范围，以及未匹配的枢纽节点。它与结果相符。
- 🟢 **G.5** 摘要已经包含主要的 arXiv 和基线条件：`once $\tau_0$ may exceed 20`、`On random node splits`、`on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ`。

#### 🔵 备注

- 🔵 **G.5** 在 arXiv 上，$\tau_0$ 网格是在报告门控在测试中落败的同一句话中被拓宽的（第 296 行：`…does not beat a constant weight with degree-matched negatives … so here we widen the grid`）。所述理由（验证选中了网格边缘）是合理的，但读起来像是由测试驱动的改动。请说明拓宽仅依据验证集作出的决定，或在表 15 中同时报告两个网格。
- 🔵 **G.5** 摘要说 `As a label-free structural score`，而 §4.3 说 `SIGReg-JEPA's settings were tuned earlier in development`。请说明它们是在什么上调参的，以免"label-free"受到质疑。
- 🔵 **G.5** §4.8 中的 WebKB 仅结构数字 `(0.263, 0.198, and 0.255; Table~\ref{tab:alignment_ablation})` 与表 11 的 PGJ 结构列（0.263, 0.195, 0.249）不同。两者都是"GCV-Ridge-Polar + signed $P_S$"，所以要么是不同的运行，要么其中一个表已过时。
- 🔵 （G.* 之外，供附录 C 的审阅者参考）`compares five alignment regularizers`（第 509 行）和 `it is best on three of six benchmarks` 指向表 5，而表 5 只有四行。


## B02 结构 (a)：S.1、S.4、S.5、S.6、S.7

仅从源文件检查（未看 PDF）：`paper/main.tex`（全部 513 行，含正文和附录）以及 `paper/tables/*.tex` 中的表格标题。S.1 检查了每一个段落。行号指 `main.tex` 中的行，仅用于帮助定位；带引号的字符串才是应当搜索的内容。

第二阶段交叉核对：第二阶段因存在 `\paragraph{Limitations.}` 而判 S.7 通过。这一点成立，但下面的内容检查发现该段落遗漏了一些弱点（见 S.7）。

---

### S.1：每段只有一个要点

#### 引言
- 🟢 通过 S.1，"Link prediction on attributed homogeneous graphs supports citation discovery"（L72）：冷启动设定、GNN 为何失效，以及以文本作为后备。
- 🟢 通过 S.1，"Text, however, ignores the multi-hop topology"（L74）：以度数门控回答"应在多大程度上信任拓扑"。
- 🟡 警告 S.1，"A structural score for the gate can come from a model trained on the observed edges"（L76）：包含两个要点。(1) 门控接受有监督得分，而我们构建了一个无标签得分。(2) PRH 和 JEPA 理论以及好视图与坏视图。修改建议：把前两句移到 L74 末尾或 L78 开头，使本段只讲理论动机。
- 🟡 警告 S.1，"We treat topology and node text as two such modalities."（L78）：先描述 PGJ 方法，然后列出三个定理结果。修改建议：在"Under a latent-position graphon model, we prove"处拆分。
- 🔴 不通过 S.1，"Experiments across 285 synthetic worlds and five Text-Attributed Graphs (TAGs) support three main findings."（L87）：一个约 330 词的段落，装有三个编号的发现、按时间顺序的 arXiv 说明，以及"label-free structure is not the strongest input"的说明。修改建议：让每个发现各占一段：(i) 从"First, the degree gate itself matters"到"per-node reliability estimate"；(ii) "Second, the gate carries over"（DEAL、双塔、LEAP）；(iii) "Third, with the gate, \method beats text cosine"。然后从"These results hold on random node splits."到末尾增加一个范围说明段。
- 🟢 通过 S.1，"Further studies clarify when the structural signal is useful."（L89）：一个要点，即度数细分。
- 🔴 不通过 S.1，"Label-free Mutual-10NN alignment (the average fraction of shared top-10 nearest neighbors"（L91）：一个段落里有五个互不相关的结果：对齐定律、视图容量对照、WebKB 异配性、锚点扩展和跨图迁移。修改建议：把 Mutual-10NN 一句单独成段。把视图对照和 WebKB 放入第二段，或删去。删去锚点和迁移从句，或移入一个简短列表。跨图迁移在这里的表述也有误（见 S.7）。

#### 理论分析
- 🟢 通过 S.1，"Let a finite latent world consist of $M$ relational states"（L98）。
- 🟡 警告 S.1，"On real power-law graphs, random-walk visitation weights nodes by degree rather than uniformly"（L100）：这句话是方法动机，却位于定义文本算子和白化编码器的段落中，紧邻一个指向证明的指针。修改建议：把它移到第 3.2 节的均匀边缘分布段落（L200），那里表达的是同一点。
- 🟢 通过 S.1，"Theorem~\ref{thm:coldstart}(a) relates unlabeled representation geometry to cold-start scoring"（L129）：一个要点，即定理 2 的适用范围。
- 🟢 通过 S.1，"An identity predictor minimizes"（L133）。
- 🟢 通过 S.1，"Figure~\ref{fig:theory} verifies all three theorems numerically"（L164）。

#### 方法
- 🟢 通过 S.1，"Given an observed graph $G_{\mathrm{obs}}"（L169）：概述。
- 🟢 通过 S.1，"On dense graphs such as WikiCS (mean observed degree 25.1)"（L174）：为何单独哪一个得分都不够。（其表述方式是另一个 S.5 问题。）
- 🟢 通过 S.1，"We combine calibrated structural and full-dimensional textual scores"（L176–183）。
- 🟢 通过 S.1，"On sparse real graphs, small disconnected components create trivial eigenvalue-1 modes"（L191）。🔵 信息：最后一句"On heterophilic graphs, we select the top-$k$ modes by magnitude"是一个变体，可以并入 bilevel 段落。
- 🟢 通过 S.1，"To scale linearly in edges without eigendecomposition"（L194–198）。
- 🟡 警告 S.1，"Because the integrand is even in $t$, quadrature over half-domain knots $t \ge 0$ halves compute"（L200）：一个计算技巧，附加在关于边缘分布失配修正的段落之后。修改建议：此处删去，因为附录 B（"half-domain symmetric Epps-Pulley quadrature"）已经说过。
- 🟢 通过 S.1，"On heterophilic graphs (Theorem~\ref{thm:heterophily}), alternating updates"（L203）。
- 🟢 通过 S.1，"Unregularized Stiefel Procrustes \citep{schonemann1966procrustes} assumes isotropic text covariance"（L208）。
- 🟢 通过 S.1，"On $m$ non-isolated observed anchor nodes"（L210–218）。
- 🟡 警告 S.1，"Before the polar step, ridge shrinkage damps low-variance text directions smoothly"（L220）：包含两个要点。(1) 岭回归加极分解带来什么，以及代价。(2) 推理时如何对候选和新节点打分。修改建议：在"Every observed candidate $u$ is centered and normalized the same way"处拆分。

#### 实证研究
- 🟢 通过 S.1，"We evaluate strict zero-edge cold-start link prediction across five homogeneous"（L242）。"For each random seed, nodes are split 70\%"（L244）和"We evaluate five frozen text encoders"（L246）同样通过。
- 🟢 通过 S.1，"Table~\ref{tab:main_results} and Figure~\ref{fig:main_bars} report the three-seed comparison"（L257）。
- 🟡 警告 S.1，"while GraphSAGE-ColdStart collapses to 0.110 MRR on SBERT (and Text-kNN-Struct lags on sparse Cora at 0.289)"（L259）：这段关于弱基线的旁白打断了稠密图与稀疏图的论述。修改建议：移到 L257，那里已经在与基线比较。
- 🟢 通过 S.1，"Between the two structural encoders, neural SIGReg-JEPA matches or exceeds"（L261）。
- 🟢 通过 S.1，"Platonic-Wiki-BERT \citep{balestriero2026platonicreasoning} tests Theorem~\ref{thm:align}"（L263）。
- 🟢 通过 S.1，"Sup-MLP-Link uses fixed settings, so it may understate"（L270）。
- 🟢 通过 S.1，"We then fuse the tower with text cosine in two ways"（L272）：一个较长的要点，即采用同样融合的双塔与 PGJ 持平或更优。
- 🔴 不通过 S.1，"The two-tower comparison shows that the gate carries over to another scorer"（L276，`\paragraph{Is the degree gate needed?}`）：包含三个要点。(1) 门控在 20 个案例中的 20 个胜过最佳固定权重。(2) 对流行度先验的长篇分析。(3) 度数匹配在高端不完整。修改建议：在"Part of the gate's advantage is popularity."处拆分。同时把最后一句"Degree matching is also incomplete at the top"移到度数匹配的讨论（L318–320）或局限性中。
- 🟢 通过 S.1，"Table~\ref{tab:gate_candidates} asks which comparisons the gate changes."（L280）：一个结论，"cross-degree ranking"。关于枢纽占比的句子支撑它。
- 🟡 警告 S.1，"A fixed weight with the popularity prior ties the gate on BookHis and for Spectral-PPR on PubMed"（L282）：这是一个关于先验的全排序结果，却放在关于各分桶最优权重的段落里。修改建议：移到 L280 或 L276 起的先验讨论中。
- 🔴 不通过 S.1，"DEAL \citep{hao2020deal} is the closest prior method"（L286）：约 300 词，涵盖四种比较：DEAL 的设计、PGJ 对比 DEAL、DEAL 加门控对比 DEAL 加恒定权重，以及 DEAL 加门控对比 PGJ。修改建议：在"Fusing DEAL's cross score with text cosine through \method's degree gate"处拆分。前一部分成为"PGJ versus DEAL"，后一部分成为"the gate on DEAL"，这样就与 L290 和 L292 的 LEAP 成对段落相匹配。
- 🟢 通过 S.1，"LEAP \citep{samy2025leap} is a recent GNN"（L290）和"For LEAP the degree gate does not carry over."（L292）。
- 🟡 警告 S.1，"Random node splits do not test what happens when new nodes arrive later"（L296）：把划分设置与 τ0 网格的叙述及门控结果混在一起。修改建议：在"text is SBERT on title and abstract."之后结束设置段，并从"With the grid of Table~\ref{tab:gate_ablation}"开始新段。
- 🟢 通过 S.1，"Popularity is a much stronger signal on this graph"（L298）和"The baselines change order as well."（L300）。
- 🟡 警告 S.1，"Table~\ref{tab:cost} compares training cost over three splits."（L304）：包含三个要点：墙钟时间、参数量（"SIGReg-JEPA stores one vector per observed node"）以及成本与精度的权衡（"Spectral-PPR's advantage is clearest on WikiCS"）。修改建议：在"Spectral-PPR's advantage is clearest"之前拆分，并把参数量一句并入 L306 中重复该点的 arXiv 句子（"stores 11.6M parameters"）。
- 🟡 警告 S.1，"Of the two prior cold-start methods, DEAL is cheap"（L306）：把 DEAL 和 LEAP 的成本与 arXiv 成本结果混在一起。修改建议：在"On the chronological arXiv split, with 369{,}033 observed edges"处拆分。
- 🟢 通过 S.1，"Table~\ref{tab:degree_breakdown} splits test edges"（L314）；"Fusion does not help in every bucket."（L316）；"Table~\ref{tab:degree_matched} tests this"（L318）；"Matching also shows how much of the structural score's high-degree advantage was popularity."（L320）；"We tried two ways to make fused scores comparable"（L322）。
- 🟢 通过 S.1，"Figure~\ref{fig:alignment_law} asks whether the quality"（L334）。
- 🔵 信息 S.1，"As an in-sample selection check"（L336）：很短，并从选择检验转向需求、理论联系和未来工作。可按现状接受。
- 🟢 通过 S.1，"Across the 16 public rows in Table~\ref{tab:main_results}, SIGReg-JEPA outperforms anonymous BadView-SSL"（L342）和"Anonymous 7-dimensional features fail to recover global coordinates"（L344）。
- 🟡 警告 S.1，"EmbTable + BadView is not an informative test of views"（L346）：包含三个要点。(1) EmbTable 加 BadView 的单元格没有信息量。(2) 定理 2(b) 未被证实。(3) 结果对初始化敏感。修改建议：把"These results do not show the practical bad-view penalty"和敏感性一句移入一个单独的短段，或放到 L344 末尾。
- 🟢 通过 S.1，"Figure~\ref{fig:anchors} measures how many paired anchor nodes"（L357）和"We also test completely unpaired alignment"（L359）。
- 🔴 不通过 S.1，"Table~\ref{tab:heterophilic} evaluates Theorem~\ref{thm:heterophily} on four real heterophilic graphs."（L366）：约 330 词，有四个要点：较早流程的崩溃、合并后的提升、仅结构的比较，以及在表 11 中隔离带符号算子。分割点也体现为一处逗号拼接："Table~\ref{tab:alignment_ablation}), Table~\ref{tab:webkb_signed} isolates the signed operator"。修改建议：在括号后加句号，并从"Table~\ref{tab:webkb_signed} isolates the signed operator"开始新段。
- 🟢 通过 S.1，"On 24.5k-node Amazon-ratings"（L368）。
- 🟢 通过 S.1，"Table~\ref{tab:cross_graph} fits one orthogonal map"（L374）：一个要点，即迁移是负面结果。

#### 相关工作
- 🔴 不通过 S.1，"\paragraph{Inductive cold-start link prediction.}"（L379）：约 350 词，混合了 GNN、Cold-Brew、DEAL 和 LEAP 与推荐系统、两处独立的定位陈述、双塔基线结果以及负采样评估。定位被说了两遍："\method instead decouples a label-free structural encoder"和"We replace local imputation with a single global orthogonal map $Q$"。修改建议：拆分为 (a) 冷启动 GNN 与填补，以一句定位结尾；(b) 推荐系统冷启动；(c) 纯文本与双塔评分器以及负采样。删去两句定位中的一句。
- 🟢 通过 S.1，"\paragraph{Structural embeddings and text-attributed graphs.}"（L382）、"\paragraph{Graph self-supervised learning.}"（L385）和"\paragraph{JEPAs and Platonic alignment.}"（L388）。

#### 结论与讨论
- 🔴 不通过 S.1，"Cold-start link prediction does not have to choose between text and structure."（L392）：约 280 词，涵盖门控的证据、其解释、其向其他得分的迁移、按时间顺序的说明、有监督结构的强度、Spectral-PPR 的成本以及 Mutual-10NN。修改建议：拆分为 (i) 门控是什么以及为何有效，直到"rather than a measure of each node's reliability."；(ii) 它在哪里能、在哪里不能迁移（DEAL、双塔、LEAP、arXiv）；(iii) 这对结构得分意味着什么（有监督对无标签、成本、编码器选择）。
- 🟢 通过 S.1，"Two empirical negative controls delineate the theoretical boundary"（L394）和"Two architectural limits define practical scope."（L396）：各自先宣告其两个条目。
- 🟡 警告 S.1，"\paragraph{Limitations.} Our evidence has six limits."（L399）：一个约 370 词的段落。仅"Third"一项就包含四个局限：领域和英文文本、小规模 WebKB、随机划分加 arXiv 结果，以及仅对 PGJ 做全排序。修改建议：使用 itemize 列表，每个局限一项，并把"Third"拆成一个范围项和一个协议项。
- 🟢 通过 S.1，"These boundaries point to three open directions"（L401）。

#### 附录
- 🟢 通过 S.1：所有证明段落（L419–481）、"\paragraph{Splits and text encoders.}"（L487）、"\paragraph{Structural JEPA training.}"（L490）、"\paragraph{GCV-Ridge-Polar alignment and fusion calibration.}"（L493）、两个 LEAP 移植段落（L500、L502），以及消融段落（L509、L511）。
- 🟡 警告 S.1，"\paragraph{View controls and unpaired alignment.}"（L496）：一个段落里有两个互不相关的设置。修改建议：在"For unpaired alignment ($m = 0$)"处拆分，并给它单独的 `\paragraph{Unpaired alignment.}`。

---

### S.4：引言中不含方法层面的细节

- 🔴 不通过 S.4，"fit by ridge regression with Generalized Cross-Validation (GCV) and no manual whitening switches"（L78）：估计器和调参细节。"Whitening switches"此时没有意义，因为它们所解决的问题直到第 3.3 节才出现。修改建议："...with one closed-form orthogonal map $Q$ fit on observed nodes."
- 🔴 不通过 S.4，"a negative-free JEPA trained on personalized PageRank (PPR) node pairs with uniform-node Epps-Pulley regularization, or a training-free Spectral-PPR decomposition"（L78）：训练目标细节。"Uniform-node Epps-Pulley regularization"在第 3.2 节之前无法理解。修改建议："either a negative-free JEPA trained on random-walk node pairs or a training-free spectral decomposition."
- 🟡 警告 S.4，"(its encoder and map use no link labels or negative edges; the gate's $\tau_0$ is still chosen on validation links)"（L78）：括号里的协议细节。修改建议：移到第 3.1 节，或缩短为"label-free"。
- 🟡 警告 S.4，"that same-node corruption incurs a nuisance floor in a constructed product-nuisance model, and that $P_S$ recovers signed link structure"（L78）：没有上下文的定理级行话（"nuisance floor"、"product-nuisance model"、$P_S$）。修改建议：用平实的话陈述主要定理，其余两项留给第 2 节。
- 🟡 警告 S.4，"(0.006 to 0.057 Mean Reciprocal Rank, MRR), and with degree-matched negatives it never loses to a constant weight plus an explicit popularity prior (6 wins, 4 ties"（L87）：胜负平计数和范围应放在第 4.3 节。修改建议：只保留一个头条数字。
- 🔴 不通过 S.4，"once its $\tau_0$ grid is widened"（L87）：超参数网格细节。在摘要中也重复为"once $\tau_0$ may exceed 20"。修改建议：从引言中删去，改为说明门控在按时间顺序的划分上仍胜过恒定权重。
- 🟡 警告 S.4，"(Pearson $r = 0.926$ across 60 configurations; $r = 0.812$ without the bad-view baseline)"（L91）：扫描层面的统计量。"The bad-view baseline"尚未被定义为一种方法。修改建议：保留一个系数，或都不保留。
- 🔴 不通过 S.4，"comes from its anonymous input features"（L91）："anonymous input features"直到第 4.1 节（L246）才有解释。修改建议：从引言中删去，或改为"comes from its input features, not its views"。
- 🔴 不通过 S.4，"On heterophilic WebKB, GCV-Ridge-Polar alignment with degree-adaptive fusion lifts MRR by 39\% to 69\% over the structure-only scores of an earlier, unregularized version of the pipeline (19\% to 34\% when both use structure only)"（L91）：它提到了一个未定义的估计器（"GCV-Ridge-Polar"）。它还与"an earlier, unregularized version of the pipeline"作比较，而读者永远看不到这个版本，它是内部开发的产物。修改建议：从引言中删去。
- 🟡 警告 S.4，"3.1\% paired anchors suffice to beat text cosine on WikiCS"（L91）：引言从未定义"anchors"。修改建议：删去，或说成"a few hundred matched nodes"。
- 🔵 信息 S.4，"Experiments across 285 synthetic worlds"（L87）：需要第 2 节才能理解背景。无害，但可以删去。
- 🟢 通过 S.4：L72 和 L74 保持在问题和动机的层面。门控公式 $w = d/(d+\tau_0)$ 本身就是贡献，因此属于引言。

---

### S.5：核心贡献部分的篇幅和细节是否足够

论文称门控为其主要贡献（"The gate is the paper's main contribution"，图 1 标题；"the mixing rule, our main contribution"，L169）。

- 🟡 警告 S.5，"\subsection{How Much to Trust Structure: Degree-Adaptive Fusion}"（L171）：这个核心贡献小节是方法部分中最短的，两个段落加一个公式（约 250 词）。编码器小节（L185–203）和对齐小节（L205–220）各自约为它的三倍长。修改建议：增加一段，解释门控为何有效，使用 L280–282 中的"cross-degree calibration"解读。说明 τ0 网格，并指向第 4.3 节中测试过的固定权重和流行度先验这些替代方案。
- 🟡 警告 S.5，"low-degree nodes carry higher structural variance"（L174），以及引言的"what its neighborhood says is more reliable the more edges it has"（L74）：方法部分把门控的动机说成是逐节点的可靠性估计。实验得出的却是相反的结论："not as an estimate of how reliable each node's structure is"（L282）。修改建议：改写 L74 和 L174 的动机，使其与跨度数校准的发现相符，或把可靠性思想表述为起初的直觉，并说明第 4.3 节对其作了修正。
- 🟡 警告 S.5，"The scalar calibration moments $(\mu_S, \sigma_S, \mu_T, \sigma_T)$ are estimated strictly on random non-isolated pairs inside $V_{\mathrm{obs}}$"（L183）：没有说明对一对已观测节点计算的是哪种结构得分：$\langle P_S s_u, s_{u'}\rangle$，还是使用第二个节点映射后文本的 $\langle P_S s_u, \hat{s}_{u'}\rangle$。两者的矩不同，而测试时的得分使用 $\hat{s}_v$。修改建议：说明是哪一个。
- 🟡 警告 S.5，"so here we widen the grid to 500"（L296）和"extending the grid to 500"（L292）：拓宽后的 τ0 网格从未列出。附录 B 只给出"$\tau_0 \in \{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}$"（L493）。修改建议：在附录 B 中列出拓宽后的网格。
- 🔵 信息 S.5：对核心贡献的实验支撑既长又详细：第 4.3 节含表 10、12、13、14 和 15，加上第 4.4 节。单薄之处只在方法描述，不在证据。
- 🟢 通过 S.5：PGJ 的各组成部分（编码器、对齐、算法 1、附录 B）都有完整说明。

---

### S.6：展示失败案例

- 🟢 通过 S.6：论文明确报告了许多失败情形：
  - 融合在低度数分桶上落后于文本："Fusion does not help in every bucket."（L316）
  - 门控在 LEAP 上失效："For LEAP the degree gate does not carry over."（L292）
  - 按时间顺序的 arXiv："label-free structure is not competitive with link-trained baselines"（L300）
  - Roman-empire："structure-only alignment stays near chance (0.527 ROC-AUC"（L394）
  - 跨图迁移："simpler baselines make this a negative result"（L374）
  - 无配对对齐："remains sensitive to discrete sign and reflection flips on SBERT"（L359）
  - CiteSeer Platonic-Wiki-BERT："the sole configuration where Sup-MLP-Link edges ahead"（L263）
  - 视图："view design shows no consistent effect"（L344）
- 🟡 警告 S.6：每个失败都是汇总数字。没有一个具体的单条测试边或查询的例子，例如在 WikiCS 上，一个低度数的真实端点（8 到 15 条边）在门控下被高度数负样本压过。这正是 L316 所描述的机制（"one ranking compares differently mixed scores"）。修改建议：增加一幅附录图或一张表，展示 2–3 个查询，给出真实端点、排名靠前的负样本及其度数和权重 $w$，以及文本和结构的 z 分数。一个具体案例能让读者看到门控失效时会发生什么。
- 🔵 信息 S.6：Roman-empire 的数字只出现在结论中（"fused scoring reaches 0.057 MRR versus 0.054 text cosine"，L394），没有表，也没有实验小节。修改建议：在表 2 中给它一行，或在第 4.9 节加一句，使这一失败案例在结果中得到报告。

---

### S.7：讨论局限性，且与实验揭示的弱点相符

- 🟢 通过 S.7，"\paragraph{Limitations.} Our evidence has six limits."（L399）：明确而具体。涵盖了有监督结构更强、LEAP 的失败、低度数上的损失、领域和划分范围、arXiv 结果、仅对 PGJ 做全排序、样本内编码器选择、理论缺口（"does not derive the degree gate"）以及 Cora 和 CiteSeer 上未匹配的枢纽节点。计数无误（六个序数项）。
- 🔴 不通过 S.7，"one orthogonal map transfers zero-shot across disjoint graphs with up to 98.7\% retention"（L91）：引言把跨图迁移作为正面结果呈现。第 4.10 节称其为负面结果（"simpler baselines make this a negative result... Raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs"，L374），表 3 的标题也与此一致。局限性中从未提及。此外，98.7% 没有出现在表 3 中，该表最大的 Ret. 为"99\%"。修改建议：从引言中删去该从句，或改写为"and transfer to unseen graphs is not better than text cosine"。可选地，把这一点加入局限性。
- 🟡 警告 S.7，"Finally, on Cora and CiteSeer the highest-degree endpoints cannot be degree-matched"（L399）：低估了第 4.3 节的结果，"the matched negatives' mean degree stays below that of the positives' existing endpoints on every graph (for example, 69.3 versus 93.3 on WikiCS)"（L276）。修改建议：说明度数匹配在每个图的高端都不完整，且在 Cora 和 CiteSeer 上最严重。
- 🟡 警告 S.7，"SIGReg-JEPA's settings were tuned earlier in development"（L304）：这种调参上的不对称不仅影响成本，也影响精度比较。每个基线都是逐种子在验证集上调参，而 SIGReg-JEPA 的设置来自较早的开发。局限性中没有提到。修改建议：把它加入局限性，并说明该调参是否使用了相同的划分。
- 🟡 警告 S.7，"run with the earlier aligner"（L263、L330、L334）和"This experiment uses a simpler low-anchor aligner instead of GCV-Ridge-Polar"（L357）：对齐定律、20 对扫描和锚点扩展的结果并未使用最终流程。局限性中没有提到。修改建议：在局限性中加一句话。
- 🟡 警告 S.7，"Second, Stage 1 is transductive over $G_{\mathrm{obs}}$"（L396）和"the empirical case for good views over bad views on real graphs remains open"（L396）：真实的局限，却位于局限性段落之外，处于"Two architectural limits define practical scope"的标题之下，因此寻找局限性的读者会发现它们分散在 L394–L399。修改建议：把 L394–L396 并入局限性列表，或将其明确标注为局限性。
- 🟡 警告 S.7，"SIGReg-JEPA takes 297\,s there, longer than the tower or DEAL, and stores 11.6M parameters"（L306）：无标签神经编码器随图增大而增长（每个节点一个向量），在 arXiv 规模下并不更便宜。这一扩展性弱点在局限性中缺失。修改建议：加入它，紧挨着"成本优势只属于 Spectral-PPR"这一点。
- 🟡 警告 S.7，"with validation choosing $\tau_0 = 20$, the top of the grid"（L296）和"Its selected $\tau_0$ is 20, the top of our grid, on every split"（L292）：默认的 τ0 网格在 arXiv 和 LEAP 上触到了上边缘。论文没有报告它在五个随机划分图上是否也触到边缘，局限性也没有讨论结果对网格的敏感程度。修改建议：在附录 B 中报告每个图所选的 τ0，如果它们位于边缘，则增加一条局限性。
- 🔵 信息 S.7，"which is within one to two seed standard deviations"（L272）：若干比较建立在 3 个种子且差距很小之上。在局限性中加一条关于统计功效的简短说明会有帮助。自助法区间覆盖的是测试边，而非种子。


## B03：结构（S.8–S.12）

来源：`paper/main.tex`（513 行）以及 `paper/tables/*.tex`（其中没有标题）。由于没有编译好的 PDF，判断依据为源文件。我重新测量了第 2 阶段的脚本结果，除下述备注外均一致。

章节大纲：Introduction · Theoretical Analysis（3 个小节）· Method（3 个小节，外加若干 `\paragraph`）· Empirical Studies（9 个小节）· Related Work（4 个 `\paragraph`）· Conclusion and Discussion（含 `\paragraph{Limitations.}`）· Appendix A Proofs（3 个小节）· Appendix B Implementation Details（仅有 `\paragraph`）· Appendix C Alignment-Regularizer Ablation（无小节）。

### S.8：相关工作置于结论之前

- 🟢 通过 **S.8**：`\section{Related Work}`（第 376 行）紧接在最后一个实证小节 `\subsection{Cross-Graph Hub Transfer}`（第 370 行）之后，且紧邻 `\section{Conclusion and Discussion}`（第 390 行）之前。引言已在前面给出读者所需的背景：度为 0 时的 GNN 坍塌（第 72 行）、JEPA 与 Platonic 假说，以及好视图与坏视图（第 76 行）。因此相关工作置后并不妨碍读者。

### S.9：相关工作应简短（2–3 个段落，每段 6–8 行，最多 4 个，每个以 `\paragraph{}` 开头）

字数统计不含引用命令，并将行内数学公式算作一个词。在 ICML 单栏中每行约 13 个词，6–8 行约为 80–105 词。

| 段落 | 字数 | ≈ 行数 | 结论 |
|---|---|---|---|
| `\paragraph{Inductive cold-start link prediction.}` | ~343 | ~26 | 🔴 约为上限的 3 倍 |
| `\paragraph{Structural embeddings and text-attributed graphs.}` | ~71 | ~5.5 | 🟢 |
| `\paragraph{Graph self-supervised learning.}` | ~87 | ~6.5 | 🟢 |
| `\paragraph{JEPAs and Platonic alignment.}` | ~100 | ~7.5 | 🟢（处于上限边缘） |

- 🟢 通过 **S.9**：每个主题都以 `\paragraph{}` 开头，且该章节没有小节。共有 4 个主题，为允许的最大值。
- 🔴 不通过 **S.9**：搜索：`\paragraph{Inductive cold-start link prediction.}`。该段约 343 词，约 26 栏行，读起来像第二个结果章节。请按以下方式压缩到约 100–130 词：
  - 删去结果句，它们已出现在第 4.3 节、引言和局限性部分：
    - "Trained and tuned on our splits, DEAL beats \method on the two densest graphs, and our degree gate improves DEAL over its best constant weight on every graph with random negatives (Section~\ref{sec:two_tower})."
    - LEAP 一句的后半部分："on our five random splits \method beats it on every graph, with or without text fusion, and the degree gate does not improve it over a constant weight"
    - 整句 "We find a tuned two-tower text model to be a strong baseline: given the same degree-adaptive fusion with text cosine, it comes within 0.014 MRR … so we attribute most of our gain to the fusion rule rather than to the structural encoder (Section~\ref{sec:two_tower})."
  - 删去重复的对比。"We replace local imputation with a single global orthogonal map $Q$ backed by spectral error bounds … and we decide per candidate pair how much to trust structure from the existing endpoint's observed degree." 重复了 "\method instead decouples a label-free structural encoder from a closed-form alignment and weights structure per candidate by the existing node's degree." 已经说过的内容。二者保留其一。
  - 缩短或删去 "GCN \citep{kipf2017gcn}, GraphSAGE \citep{hamilton2017graphsage}, SEAL \citep{zhang2018seal}, and BUDDY \citep{chamberlain2023buddy} generalize to unseen edges …"。引言（第 72 行）已列出同样的四个模型，并说明了同样的度为零时坍塌的问题。
  - 可选：将 "Link-prediction scores also depend on how negatives are drawn … \citep{li2023evaluating}; we therefore also report degree-matched negatives" 移到实验设置（第 4.1 节），因为负样本的选择在那里确定。
  - 应保留的内容：一行关于度为 0 时 GNN 的说明（附 H2GCN）、Cold-Brew、作为最接近方法的 DEAL 加一句对比、仅说明 LEAP 的机制、推荐系统冷启动，以及纯文本和双塔回退方案。
- 🟡 警告 **S.9**：搜索：`Empirically, the aligned structural score is most useful as a degree-weighted complement to text rather than as a standalone scorer`。这是 `\paragraph{JEPAs and Platonic alignment.}` 的结尾句，它复述的是结果而非相关工作，并使该段停留在长度上限边缘。请删除。前一句 "We extend this theory to attributed graphs, bound cold-start link error, prove signed spectral recovery …" 重复了引言中的贡献，可压缩为一个从句。
- 🔵 信息 **S.9**：搜索：`\paragraph{Structural embeddings and text-attributed graphs.}`。该主题约 71 词，足够短，可并入冷启动段落或图自监督学习段落。这样主题数就从最多的 4 个变为推荐的 3 个。此项为可选。
- 🔵 信息 **S.9**：第 2 阶段吻合：它报告第一段为 350 词，4 个主题为通过。第 2 阶段将第一段评为警告。我评为不通过，因为它约为 6–8 行目标的三倍，而不是略有超出。

### S.10：结论应超出摘要

将 `\section{Conclusion and Discussion}` 与摘要（第 67 行）逐句比较：

| 结论句（可搜索的开头） | 摘要中是否出现？ | 是否超出摘要？ |
|---|---|---|
| "Cold-start link prediction does not have to choose between text and structure." | 否 | 是：一个框架性的结论 |
| "A new node has no edges, but the node it may link to often does, and weighting …" | 是（摘要第 1–4 句） | 复述 |
| "Our controls locate the gain in the gate." | 隐含 | 轻度解释 |
| "With the component scores fixed, the gate beats the best constant weight on every graph, and its gain survives …" | 是（摘要第 4 句） | 增加了 "not explained solely by node popularity" |
| "It comes mostly from ranking existing nodes of different degrees against each other, which makes the gate a cross-degree calibration …" | 前半句是（摘要第 5 句） | 是：将其解读为跨度数校准而非逐节点可靠性 |
| "The gate also improves a supervised two-tower model … but it does not improve LEAP, so it is not a fusion rule for every structural score." | 是（摘要第 6 句） | 增加了一项推论 |
| "Under chronological arrival on ogbn-arxiv … so the case for label-free structure rests on random node splits." | 是（摘要第 4 句和第 9 句） | 增加了关于适用范围的推论 |
| "The structural score matters less than how much it is trusted: …" | 部分（摘要第 8–9 句） | 是：一种解释 |
| "Label-free Mutual-10NN alignment may help choose text encoders, but this still needs validation on held-out graphs." | 否 | 是 |
| 段落 "Two empirical negative controls delineate the theoretical boundary of Theorem~\ref{thm:align}."（Roman-empire；无配对 $m=0$） | 否 | 是：理论不再适用的边界 |
| 段落 "Two architectural limits define practical scope." | 否 | 是 |
| `\paragraph{Limitations.}`（六项局限） | 否 | 是 |
| "These boundaries point to three open directions: …" | 否 | 是：面向未来 |

- 🟢 通过 **S.10**：结论远远超出摘要。它将门控解释为跨度数校准，指出无标签情形依赖于随机划分，为定理 1 设定了边界情形，给出六项明确的局限，并提出三个未来方向，这些摘要中都没有。章节标题为 "Conclusion and Discussion"，与指南的建议一致。
- 🔵 信息 **S.10**：搜索：`A new node has no edges, but the node it may link to often does`。第一段 9 句中约有 6 句以相同顺序沿用摘要的发现。每句都增加了解释性从句，因此不是凑数。不过，仍可通过删去结果复述来缩短该段，例如 "With the component scores fixed, the gate beats the best constant weight on every graph"，只保留 "so …" 的推论。
- 🔵 信息 **S.10**（结构）：局限性出现在三个位置：段落 "Two architectural limits define practical scope."、段落 "Two empirical negative controls delineate the theoretical boundary"，以及 `\paragraph{Limitations.}`（"Our evidence has six limits."）。可考虑将前两者并入 Limitations 段落，或将其标为讨论，以便读者在一处找到所有局限。

### S.11：方法和分析章节使用简短而具体的标题

标准标题保持原样即可："Introduction"、"Related Work"、"Conclusion and Discussion"、"Experimental Setup"、"Main Results"、"Implementation Details and Hyperparameters"。

- 🟡 警告 **S.11**：搜索：`\section{Method}`。这是指南建议避免用于方法章节的通用标签。各小节已经体现了核心思想，因此不难写出描述性标题，例如 "Trusting Structure by Degree" 或 "Degree-Gated Fusion of Structure and Text"。
- 🔵 信息 **S.11**：搜索：`\section{Theoretical Analysis}`。该标题较通用但可以接受。更具体的替代方案是说明理论表明了什么，例如 "When Do Topology and Text Align?"
- 🔵 信息 **S.11**：搜索：`\section{Empirical Studies}`。这是标准标签（类似 "Experiments"），没有问题。
- 🟢 通过 **S.11**：这些标题简短而具体，其中若干采用了指南推荐的提问或描述风格："Latent-Position Graphons"、"Alignment and Nuisance"、"Heterophilic Linear Predictors"、"Topology-Only Structural Encoders"、"Aligning Structure to Text"、"The Gate across Structural Scores"、"Where Structure Helps: Degree Breakdown"、"Choosing a Text Encoder without Labels"、"Capacity Versus View Control"、"Few-Shot Anchor Scaling"、"Heterophilic Graphs"、"Alignment-Regularizer Ablation"。
- 🔵 信息 **S.11**：搜索：`\subsection{How Much to Trust Structure: Degree-Adaptive Fusion}`。这是一种好风格：问题加方法名称。它有 8 个词，是正文中最长的标题，只用 "Degree-Adaptive Fusion" 也可以。
- 🔵 信息 **S.11**：搜索：`\subsection{Cross-Graph Hub Transfer}`。"Hub" 一词与该小节所描述的内容不符：它描述的是将一个映射 $Q_{\mathrm{src}}$ 零样本地应用到不相交的图上，这是一个负面结果。"Cross-Graph Transfer of $Q$" 会更具体。
- 🟡 警告 **S.11**：搜索：`\subsection{Proof of Theorem~\ref{thm:coldstart} (Cold-Start Link Error and Nuisance Leakage)}` 和 `\subsection{Proof of Theorem~\ref{thm:heterophily} (Learned Linear Predictor \texorpdfstring{$P_S$}{P\_S})}`。这些标题有 8–10 个词，且重复了定理名称。更短的选择："Proof of Theorem~2" 和 "Proof of Theorem~3"，或 "Proof of Theorem~2 (Cold-Start Error)"。`\subsection{Proof of Theorem~\ref{thm:align} (Graph Platonic Alignment)}` 可以接受，但为保持一致也可同样缩短。
- 🔵 信息 **S.11**：搜索：`\section{Complete Proofs of Theorems 1, 2, and 3}`。定理编号是手工输入的，而各小节使用了 `\ref`。如果定理重新编号，该标题就会出错。请使用 "Proofs" 或 `\ref`。

### S.12：无 subsubsection；没有只含一个小节的章节

- 🟢 通过 **S.12**：`main.tex` 和 `tables/*.tex` 中都没有 `\subsubsection`。
- 🟢 通过 **S.12**：各章节的小节数：Theoretical Analysis 为 3，Method 为 3，Empirical Studies 为 9，Appendix A 为 3。Introduction、Related Work、Conclusion and Discussion、Appendix B 和 Appendix C 没有小节。没有任何章节恰好只有一个小节。Method 在第一个小节之前有一个简短的引导段落（第 169 行），这没有问题。
- 🔵 信息 **S.12**：搜索：`\subsection{Topology-Only Structural Encoders}` 和 `\subsection{The Gate across Structural Scores}`。这两个小节使用 `\paragraph{}` 来组织子主题（分别为 3 个和 6 个），而不是更深一层的标题。这符合指南的意图。

### 统计

🔴 1 · 🟡 3 · 🟢 7 · 🔵 11


## B04 语言（a）：L.1、L.2、L.4、L.5、L.6

范围：`paper/main.tex`（所有章节、图注、算法、附录）以及 `paper/tables/*.tex` 中的每一条表注。依据源文件判断，没有 PDF。第 2 阶段脚本结果已人工再次核对。第 2 阶段对 L.1、L.5 和 L.6 报告为通过。人工通读发现了冗词，以及其词表遗漏的几个带 AI 腔的词（见下）。

摘要：🔴 2 · 🟡 64（L.1 23，L.4 36，L.5 1，L.6 4）· 🟢 3 · 🔵 4

---

### L.1：删减或缩短词语和短语

- 🟡 **L.1** `In the strict cold-start inductive regime, a newly arriving node carries text attributes but zero observed edges.`（l.72）→ "In strict inductive cold start, a new node has text but no observed edges."
- 🟡 **L.1** `This suggests a simple question: if we can express`（l.74）→ "If we can express an existing node's topology in the same space as text, how much should a cold-start scorer trust it, and when?"（去掉引导语）。
- 🟡 **L.1** `and we find that it, rather than the structural encoder, is what makes structure useful in cold start`（l.74）→ "and we find that the rule, not the structural encoder, makes structure useful in cold start"（这也消除了指代不清的 "it"）。
- 🟡 **L.1** `support three main findings`（l.87）→ "support three findings"。
- 🟡 **L.1** `so its gain is not explained solely by popularity`（l.89）→ "so popularity alone does not explain its gain"。同样的模式也出现在 `so it is not explained solely by node popularity`（l.392）。
- 🟡 **L.1** `which makes it a candidate criterion for choosing text encoders`（l.91）→ ", a candidate criterion for choosing text encoders"。
- 🟡 **L.1** `observed through two separate modalities`（l.98）→ "observed through two modalities"。
- 🟡 **L.1** `this gap between idealized $D$ and walk marginals directly motivates our uniform-node regularization`（l.100）→ "...motivates..."（删去 "directly"）。另外 `Appendix~\ref{app:proofs} contains full proofs of all three theorems.` → "Appendix A proves all three theorems."
- 🟡 **L.1** `To accommodate signed graphons where connected nodes play distinct roles`（l.133）→ "For signed graphons, where connected nodes play distinct roles,"。
- 🟡 **L.1** `When $d_u = 0$, $w(0) = 0$ falls back to calibrated text similarity`（l.183）→ "At $d_u = 0$ the score reduces to calibrated text similarity"。另外 `relies primarily on` → "relies mostly on"（与 l.74 和图 1 图注一致）。
- 🟡 **L.1** 强调词 "strict/strictly" 被用作填充词，用 "only" 或什么都不用即可（证明中的用法，l.454、458 和 467，是数学意义上的且正确，保留）：
  - `are estimated strictly on random non-isolated pairs inside`（l.183）→ "are estimated only on random non-isolated pairs in"
  - `operator $P_S$ strictly on $E_{\mathrm{obs}}$`（l.191）→ "operator $P_S$ on $E_{\mathrm{obs}}$ only"
  - `strictly on observed anchors (zero validation or test leakage)`（l.214）→ "only on observed anchors (no validation or test data)"
  - `500 strictly filtered non-neighbor candidates`（l.244）→ "500 filtered non-neighbor candidates"
  - `minimizing $\mathrm{GCV}(\lambda)$ strictly on anchors` 和 `is selected strictly on validation cold-start MRR`（l.493）→ "on anchors only" 和 "is selected on validation cold-start MRR"
  - `All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits`（l.487）→ "All experiments use leakage-free 70/15/15\% node splits"
  - `on identical strict splits and candidate sets`（tab12 和 tab14 图注）→ "on the same splits and candidate sets"
- 🟡 **L.1** `We resolve this marginal mismatch by evaluating`（l.200）→ "We fix this by evaluating"。另外 `halves compute with exact numerical equivalence` → "halves compute and gives identical results"。
- 🟡 **L.1** `is automatically symmetric for symmetric $K_S$`（l.203）→ "is symmetric for symmetric $K_S$"。
- 🟡 **L.1** `Real frozen embeddings span anisotropic FastText averages`（l.208）："span" 用词不当，且与线性代数中的含义冲突。→ "Real frozen embeddings include anisotropic FastText averages"。
- 🟡 **L.1** `score calibration to guarantee zero leakage`（l.244）→ "score calibration, so no validation or test edge leaks"。
- 🟡 **L.1** `against visual photographs rather than citations or hyperlinks`（l.263）冗余 → "against photographs rather than citations or hyperlinks"。另外 `is the sole configuration where Sup-MLP-Link edges ahead` → "is the only configuration where Sup-MLP-Link leads"。
- 🟡 **L.1** `which is within one to two seed standard deviations`（l.272）→ "within one to two standard deviations across seeds"。
- 🟡 **L.1** `rises only from between 0.21 and 0.46 at degree 1 to between 0.40 and 0.57 at degree 16 or more, while the gate's weight rises from between 0.05 and 0.11 to between 0.71 and 0.90`（l.282）→ "rises only from 0.21–0.46 at degree 1 to 0.40–0.57 at degree 16 or more, while the gate's weight rises from 0.05–0.11 to 0.71–0.90"。
- 🟡 **L.1** `with three changes, the main one being that we train its connector`（l.290）→ "with three changes, chiefly that we train its connector"。
- 🟡 **L.1** `exhibits a step drop in world-explained fraction`（l.164）→ "drops sharply in world-explained fraction"。`exhibits rotational symmetry ambiguity`（图 4 图注，l.353）→ "is ambiguous up to rotation"。
- 🟡 **L.1** `We also test completely unpaired alignment`（l.359）→ "We also test unpaired alignment"。`breaks those symmetries immediately` → "breaks those symmetries"。`Completely unpaired alignment ($m = 0$) similarly remains vulnerable`（l.394）→ "Unpaired alignment ($m = 0$) is also vulnerable"。
- 🟡 **L.1** `140 epochs on PubMed ($M = 128$ slices), and 100 epochs on 41.6k-node BookHis ($M = 128$ slices)`（l.490）："$M = 128$ slices" 重复了三次。→ 只说一次："Training runs for 120 epochs on Cora, CiteSeer and WikiCS, 140 on PubMed and 100 on 41.6k-node BookHis, all with $M = 128$ slices."
- 🟡 **L.1** `incremental spectral or stochastic updates for incorporating newly accumulated edges after a cold-start node arrives`（l.401）→ "incremental spectral or stochastic updates that add a cold-start node's new edges"。
- 🔵 **L.1** `its training-free spectral variant trains 4 to 20 times faster`（摘要，l.67）和 `its training-free Spectral-PPR variant trains 4 to 20 times faster`（l.87）：说一个“免训练”的方法在“训练”读起来自相矛盾。→ "...variant runs 4 to 20 times faster than training a tuned two-tower model"。

### L.2：不使用对贡献作客观褒扬的词

- 🟢 **L.2** 已检查 novel、critical、crucial、significant、remarkable、powerful、principled、elegant、superior 及类似词。没有一个用于描述贡献。"critical" 仅出现在引用键中（`platonov2023critical`），"significance" 仅出现在 `rather than as significance tests` 中。"strong/stronger"（15 处）总是用于描述基线、信号或同配性，从不用于 PGJ。全文措辞克制：`We do not claim that the JEPA structural encoder outperforms supervised link learning.`
- 🔵 **L.2** `a single global orthogonal map $Q$ backed by spectral error bounds`（l.379）和 `zero-toggle GCV-Ridge-Polar`（l.368）有些偏宣传，尽管并非禁用词。可选："a single global orthogonal map $Q$ with a spectral error bound (Theorem 2)"。
- 🔵 **L.2**（准确性，供其他审查者参考）图 1 图注写道 `it beats a constant mixing weight on every graph we test and also improves supervised structural scores`。但正文说门控对 LEAP 没有帮助（l.292）。在 arXiv 上，只有在加宽 $\tau_0$ 网格后它才胜过常数权重，并且在那里它对双塔模型也不再有帮助（l.300）。这是一个过宽的论断，而不是用词问题。已转交主张/一致性审查者。

### L.4：句式多样；which/that/and/-ing 的过度使用

先用脚本测量（去除数学公式），再人工通读。凡 45 词以上或含 4 个及以上 "and" 的句子，只要拆分有益，均列出。附录超参数段落中长但清楚的列表句不动，除非另有说明。

- 🔴 **L.4**（逗号粘连，亦属 L.3）`and 0.255; Table~\ref{tab:alignment_ablation}), Table~\ref{tab:webkb_signed} isolates the signed operator:`（l.366）。两个独立分句在一个 79 词的句子中仅用逗号连接。→ 在 "(0.263, 0.198, and 0.255; Table 5)." 后结束句子，另起一句："Table 11 isolates the signed operator: ..."
- 🔴 **L.4**（逗号粘连，亦属 L.3）`The gate again does not help LEAP, it helps DEAL ($+0.055$ random`（l.300）→ "The gate again does not help LEAP. It helps DEAL (+0.055 random, +0.014 matched over a constant weight), but for the two-tower model it no longer beats a constant weight (0.584 versus 0.586)."
- 🟡 **L.4** 摘要：`Link-supervised structure scores higher there, and on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ.` "and … and … and" 的连锁使分组不清。→ "Link-supervised structure scores higher there. On arXiv, a text-plus-popularity score beats PGJ, and so do LEAP and DEAL fused with text."
- 🟡 **L.4** 摘要：`this degree gate beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives and when each new node ranks all observed nodes, and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20.` 连串的 "also … and when … and on" 难以解析。→ "...this degree gate beats the best constant mixing weight on five text-attributed graphs. It still wins with degree-matched negatives and when each new node ranks all observed nodes, and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20."
- 🟡 **L.4** `Platonic Graph Alignment (\method), our label-free structural score (its encoder and map use no link labels`（l.78，57 词，同位语内嵌括号）→ "Platonic Graph Alignment (PGJ) is our label-free structural score: its encoder and map use no link labels or negative edges, though the gate's $\tau_0$ is still chosen on validation links. PGJ maps a topology-only structural encoder to a frozen text encoder with one closed-form orthogonal map $Q$, fit by ridge regression with GCV and no manual whitening switches."
- 🟡 **L.4** `Under a latent-position graphon model, we prove that cross-modal misalignment bounds`（l.78）有三个 "that"。→ "Under a latent-position graphon model, we prove three results: cross-modal misalignment bounds cold-start link-score error against a structural oracle; same-node corruption incurs a nuisance floor in a constructed product-nuisance model; and $P_S$ recovers signed link structure (Section 2)."
- 🟡 **L.4** `With the calibrated structure and text scores held fixed, it beats the best constant mixing weight`（l.87，59 词）→ 在 "and with degree-matched negatives it never loses…" 之前拆分："...(0.006 to 0.057 MRR). With degree-matched negatives it also never loses to a constant weight plus an explicit popularity prior (6 wins, 4 ties; Section 4.3)."
- 🟡 **L.4** `Second, the gate carries over to some other structural scores but not all:`（l.87，68 词，4 个 "and"）→ "Second, the gate carries over to some other structural scores but not all. It improves a tuned supervised two-tower text model over its best constant weight on all seven configurations we test. For DEAL it beats the best constant weight in 8 of 10 graph and negative-set combinations and ties in 2, but for LEAP it wins in only 2 of 10 and loses in 4."
- 🟡 **L.4** `Third, with the gate, \method beats text cosine on all 16 public TAG configurations`（l.87，63 词）→ 在 "and its training-free Spectral-PPR variant" 之前拆分："...LEAP on every graph with or without text fusion. Its training-free Spectral-PPR variant is also 4 to 20 times faster than the tuned two-tower..."
- 🟡 **L.4** `Label-free Mutual-10NN alignment (the average fraction of shared top-10 nearest neighbors`（l.91，59 词）→ 在 "(... $r = 0.812$ without the bad-view baseline)." 后结束。然后："Within every graph and good-view structural encoder, it also ranks the best text encoder first in sample, so it is a candidate criterion for choosing text encoders."
- 🟡 **L.4** `On heterophilic WebKB, GCV-Ridge-Polar alignment with degree-adaptive fusion lifts MRR by 39\%`（l.91，58 词，一句话里有三个互不相关的结果）→ 拆成三句：WebKB 的提升；"3.1% paired anchors suffice to beat text cosine on WikiCS."；"One orthogonal map transfers zero-shot across disjoint graphs with up to 98.7% retention."
- 🟡 **L.4** `Across an 800-node 4-block cyclic stochastic block model (SBM) from strong heterophily`（l.164，53 词）→ "...raw text cosine drops to 0.393 ROC-AUC and identity-predictor JEPA to 0.499. Signed spectral JEPA reaches 0.685, and our neural bilevel predictor JEPA (Section 3) reaches 0.711."
- 🟡 **L.4** `Given an observed graph $G_{\mathrm{obs}} = (V_{\mathrm{obs}}, E_{\mathrm{obs}})$ and frozen node text embeddings`（l.169，49 词，-ing 连锁 "Given … mixing … that compares … mapped"）→ "...\method scores a candidate link between a new node $v$ and an existing node $u$ by mixing two calibrated scores. One is text cosine. The other compares $u$'s topology-only embedding with $v$'s text mapped into the same space."
- 🟡 **L.4** `Scaling the integral by batch size $B$ maintains full effective rank against mean squared error (MSE) invariance, followed after training by one regularized degree-smoothed propagation step`（l.198）："followed after training by" 从句悬空。→ "...against mean squared error (MSE) invariance. After training, we apply one regularized degree-smoothed propagation step on $G_{\mathrm{obs}}$."
- 🟡 **L.4** `Each positive cold-start test edge is ranked against 500 strictly filtered non-neighbor candidates (100 on WebKB), reporting Mean Reciprocal Rank (MRR)`（l.244）：分词 "reporting" 悬空，因为边并不会报告。→ "...candidates (100 on WebKB). We report MRR, Hits@10 and matched 1:1 ROC-AUC."
- 🟡 **L.4** `Baselines include raw text cosine, Sup-MLP-Link (a 2-layer multilayer perceptron`（l.246，59 词，4 个 "and"，括号嵌套）→ 将 BadView-SSL 的定义移到单独一句："...and BadView-SSL. BadView-SSL is a 2-layer GCN over anonymous log-degree and 6-step random-walk features, trained with the same SIGReg loss on two edge-drop and feature-mask corruptions of the same node."
- 🟡 **L.4** 图 3 图注 `(b) The same fusion rule with different sources of structure (3 seeds, error bars show $\pm 1$ std`（l.253，61 词）→ "...a supervised two-tower text model given the same fusion comes within 0.014 MRR of fused SIGReg-JEPA on Cora and CiteSeer and beats it on PubMed, both WikiCS configurations and BookHis. The gain therefore comes from the fusion rule."
- 🟡 **L.4** `In the extended 20-pair sweep, run with the earlier aligner and also covering Platonic-Wiki-BERT on CiteSeer and PubMed,`（l.263，46 词，从句前置）→ "The extended 20-pair sweep, run with the earlier aligner, also covers Platonic-Wiki-BERT on CiteSeer and PubMed. There, CiteSeer Platonic-Wiki-BERT is the only configuration where Sup-MLP-Link leads (0.224 versus 0.218)."
- 🟡 **L.4** `Table~\ref{tab:two_tower} adds a stronger supervised baseline: one MLP tower maps each node's frozen text embedding`（l.270，49 词，"chosen … stopping"）→ "...links are scored by dot product. Loss (InfoNCE, or BCE with 3:1 random negatives), width, learning rate and stopping epoch are chosen per seed on validation cold-start MRR."
- 🟡 **L.4** `Most of \method's gain over text-only baselines therefore comes from degree-adaptive fusion`（l.272，46 词）→ 在 "with text." 后结束。然后："A supervised text tower trained on the observed edges supplies a comparable structural signal on Cora and CiteSeer and a stronger one on the three largest graphs."
- 🟡 **L.4** `When each new node ranks every observed node, the gate beats a fixed weight on all ten graph and encoder pairs`（l.280，57 词）→ 在分号处拆分："...excluding zero. In this setting a fixed weight barely moves MRR from text cosine on Cora, CiteSeer and BookHis ($-0.004$ to $+0.007$)."
- 🟡 **L.4** `The gate does not get there by filling the top of the list with hubs: among its top 100 candidates`（l.280，58 词）→ "The gate does not get there by filling the top of the list with hubs. Among its top 100 candidates, the share of existing nodes with 16 or more observed edges is at most 0.3 percentage points above their share among true neighbors (for example, ...)."
- 🟡 **L.4** `Within each degree bucket, the structure weight that best separates positives from negatives`（l.282，53 词，4 个 "and"，"between X and Y" 句式）→ 应用上面的 L.1 范围修改。然后拆分："Within each degree bucket, the structure weight that best separates positives from negatives on validation (a linear discriminant) rises only from 0.21–0.46 at degree 1 to 0.40–0.57 at degree 16 or more. The gate's weight rises from 0.05–0.11 to 0.71–0.90."
- 🟡 **L.4** `With random negatives, \method beats DEAL on Cora and PubMed with both encoders`（l.286，56 词，5 个 "and"）→ 在分号处拆分："...(by 0.016 to 0.046). With degree-matched negatives it also loses on PubMed, and only Spectral-PPR on WikiCS ties DEAL."
- 🟡 **L.4** `The gain comes from the gate rather than from adding text: mixing the same two scores at the best constant weight`（l.286，61 词）→ "The gain comes from the gate rather than from adding text. Mixing the same two scores at the best constant weight changes DEAL's MRR by only $-0.013$ to $+0.012$. The gate beats that constant weight in 8 of 10 cases (by up to 0.049) and ties in the other 2, both with degree-matched negatives on the dense WikiCS and BookHis."
- 🟡 **L.4** `Against LEAP plus a constant weight it wins in 2 of 10 graph and negative-set combinations`（l.292，49 词，5 个 "and"；失败幅度 "by 0.015 to 0.047" 离 "loses" 太远）→ "Against LEAP plus a constant weight, it wins in 2 of 10 graph and negative-set combinations (degree-matched negatives on Cora and CiteSeer), ties in 4 and loses in 4. The losses, by 0.015 to 0.047, are with random negatives on PubMed, WikiCS and BookHis and with degree-matched negatives on BookHis."
- 🟡 **L.4** `With the grid of Table~\ref{tab:gate_ablation}, validation chooses $\tau_0 = 20$, the top of the grid, on every seed`（l.296，50 词）→ 在 "so here we widen" 之前拆分："...($-0.003$ for SIGReg-JEPA, $-0.020$ for Spectral-PPR). We therefore widen the grid to 500, and validation then chooses $\tau_0 = 50$ on every seed."
- 🟡 **L.4** `LEAP is the most expensive method we run: its selected setting trains for 3{,}925 to 10{,}000 epochs`（l.306，49 词）→ 在 "and its validation search" 之前拆分："...on every graph. Its validation search covers 12 settings, which we do not time."
- 🟡 **L.4** `Standardizing the fused score within each degree bucket on random observed pairs recovers much of the low-degree loss`（l.322，68 词）→ "...(for example, 0.139 to 0.225 MRR for WikiCS edges with $d_u$ from 8 to 15). But it also removes the higher base rate of links to high-degree nodes, so overall MRR falls on all four graphs under random negatives (by 0.021 to 0.058) and does not rise under matched negatives."
- 🟡 **L.4** `Across all 60 combinations of dataset, text encoder, and structural encoder in the full 20-pair sweep`（l.334，50 词）在很大程度上重复了图 5 图注。→ 缩短为 "Across the 60 combinations of Figure 5, label-free Mutual-10NN alignment correlates with structure-only zero-edge cold-start MRR (Pearson $r = 0.926$, Spearman $\rho = 0.846$)."
- 🟡 **L.4** `Combining closed-form GCV-Ridge-Polar alignment, symmetric signed operators, and degree-adaptive fusion lifts five-seed MRR`（l.366，49 词，以 "while recovering" 分词结尾）→ "...(reaching 0.304 on Wisconsin, 0.232 on Cornell, and 0.322 on Texas). It also recovers Cornell ROC-AUC to 0.819 (0.835 for symmetric neural bilevel)."
- 🟡 **L.4** `On 24.5k-node Amazon-ratings, where raw FastText word averages are heavily anisotropic, zero-toggle GCV-Ridge-Polar raises`（l.368，54 词，三个动词连锁）→ 在 "(0.167 to 0.241)" 之后拆分："It reaches the ROC-AUC of manual FastText whitening (...) and 0.275 fused MRR (versus 0.293 with manual whitening) with no dataset-specific switch."
- 🟡 **L.4** `$Q_{\mathrm{src}}$ scores within 0.003 MRR of the top 64 principal directions of the source text, which use no edges, on four pairs`（l.374，49 词；"which use no edges" 这个插入语把动词和 "on four pairs" 隔开）→ "On four pairs, $Q_{\mathrm{src}}$ scores within 0.003 MRR of source-text PCA (the top 64 principal directions, which use no edges). It is 0.038 below PCA from WikiCS to Cora with SBERT and 0.016 above it with OpenAI emb-3. $Q_{\mathrm{tgt}}$ beats target-text PCA on only two pairs."
- 🟡 **L.4** `We replace local imputation with a single global orthogonal map $Q$ backed by spectral error bounds and requiring no supervised teacher GNN`（l.379；"backed … requiring … from" 连锁）→ "We replace local imputation with one global orthogonal map $Q$ that has a spectral error bound and needs no supervised teacher GNN or negative sampling. We also decide per candidate pair how much to trust structure from the existing endpoint's degree."
- 🟡 **L.4** `We find a tuned two-tower text model to be a strong baseline: given the same degree-adaptive fusion`（l.379，61 词）→ "...it comes within 0.014 MRR of our fused structural scores on Cora and CiteSeer and beats them on PubMed, WikiCS and BookHis. We therefore attribute most of our gain to the fusion rule rather than to the structural encoder (Section 4.3)."
- 🟡 **L.4** `First, our label-free structure is not the strongest input to the gate:`（l.399，65 词）→ 在 "and DEAL with the gate" 之前拆分："...and beats it on PubMed, WikiCS and BookHis. DEAL with the gate beats both PGJ variants or ties them on every graph. We therefore make no claim that self-supervised structure beats supervised link learning."
- 🟡 **L.4** `These boundaries point to three open directions: incremental spectral or stochastic updates for incorporating newly accumulated edges`（l.401，52 词，四个 -ing 形式：incorporating、accumulated、initializing、arriving、extending）→ 使用简短列表，每个从句一个方向："These boundaries suggest three directions: updating the spectral or stochastic encoder as a cold-start node gains edges; initializing warm-start pairwise link predictors with $\hat{s}_v$ for nodes arriving with one to three edges; and extending Theorem 3 to multi-relational knowledge graphs with relation-specific operators $P_r$."
- 🟡 **L.4** 含一个过长句子的表注：
  - tab14：`LEAP is trained only on $E_{\mathrm{obs}}$; anchor count, dropout, learning rate, training length`（76 词）→ 在分号处拆成 "LEAP is trained only on $E_{obs}$. Anchor count, ... are chosen on validation. '+ fixed $w$' and '+ gate' fuse ..."
  - tab15：`Candidates: 500 random negatives, 100 degree-matched, 100 of exactly the positive's degree`（63 词，因为断句器把它和下一句连成了一句）→ 作为列表没问题，但应把 "'Prior' adds ..." 单独成句（它本来就是；编辑后请确认 "all observed papers" 之后的句号仍然保留）。
  - tab12：`DEAL is trained only on $E_{\mathrm{obs}}$; its learning rate, training length (100 to 800 epochs)`（56 词，"training … mixing … fuse"）→ 在分号处拆分。
- 🟢 **L.4** 任何地方都没有过度使用 "which"（每句至多一个）。段落中短句与长句相间，例如 `This is the pattern the fusion rule assumes.`、`It is not a ranking guarantee.`、`The score distributions agree.` 和 `Our controls locate the gain in the gate.` 问题在于上面列出的那些 45 到 80 词的长句连成一串，它们集中在引言和第 4.3 节。

### L.5：不得出现无引用的 "commonly assumed / widely believed" 类主张

- 🟢 **L.5** 没有 "commonly assumed"、"widely believed"、"it is well known" 或类似措辞。关于既有做法的主张都有引用：`Standard graph neural networks (GNNs) such as GCN \citep{kipf2017gcn}`（l.72）、`random negatives can make the task easy \citep{li2023evaluating}`（l.379）和 `are the natural cold-start fallback`（引自 `huang2013dssm,yi2019sampling`，l.379）。
- 🟡 **L.5** 摘要 `so cold-start link prediction usually falls back on text similarity`（l.67）以及与之对应、未加引用的引言主张 `Text-only scorers avoid this collapse`（l.72）陈述了全领域的做法。摘要无法引用，但引言应该引用：在正文首次出现该主张的位置加上引用（例如 `huang2013dssm` 或 `zheng2022coldbrew`，如相关工作中所做），或改写为 "a common fallback is text similarity, which needs no edges"。

### L.6：不使用陈词滥调或带 AI 腔的词

- 🟡 **L.6** `Two empirical negative controls delineate the theoretical boundary of Theorem~\ref{thm:align}.`（l.394）→ "Two negative controls show where Theorem 1 stops applying."
- 🟡 **L.6** `Two architectural limits define practical scope.`（l.396）是一句套话，信息量很少。→ "Two architectural limits remain."（或并入 Limitations 段落）。
- 🟡 **L.6** `through the good-view versus bad-view nuisance lens of \citet{balestriero2026prh}`（l.385）→ "using the good-view versus bad-view nuisance analysis of Balestriero et al."
- 🟡 **L.6** "exhibit(s)"（l.164 和图 4 图注 l.353）与 "accommodate"（l.133）是浮夸的动词。平实的替换见 L.1（"drops"、"is ambiguous up to rotation"、"For signed graphons"）。
- 🔵 **L.6** delve、underscore、leverage、harness、seamless、pivotal、landscape、realm、intricate、showcase、notably、crucially、furthermore 或 moreover 均未出现。除上述四项外，第 2 阶段对这些词表的通过结论成立。


## B05 — L.3 语法、拼写、笔误（第 1 部分：标题至 Method）

检查范围：`main.tex` 第 46–234 行（标题、摘要、Introduction、图 1 图注、Theoretical Analysis 含定理 1–3 和图 2 图注、Method 含算法 1）。每一句都已通读。第 2 阶段脚本结果（无重复词，无缩写形式）已再次核对并确认。

统计：🔴 3 · 🟡 13 · 🔵 8 · 🟢 4

### 🔴 不通过

- 🔴 不通过 **[L.3]** 句子无法解析（悬空分词；"followed after training by" 没有合理的主语），第 198 行：`Scaling the integral by batch size $B$ maintains full effective rank against mean squared error (MSE) invariance, followed after training by one regularized degree-smoothed propagation step on $G_{\mathrm{obs}}$.` → `Scaling the integral by batch size $B$ keeps full effective rank against the mean squared error (MSE) invariance term. After training, we apply one regularized degree-smoothed propagation step on $G_{\mathrm{obs}}$.`
- 🔴 不通过 **[L.3]** 摘要中的悬空修饰语（"we" 不是结构得分），第 67 行：`As a label-free structural score, we map topology-only embeddings into text space with one closed-form orthogonal map (PGJ).` → `For a label-free structural score, we map ... (PGJ).` 或 `Our label-free structural score, PGJ, maps ...`。另请注意方向问题：Method（第 183、220 行；图 1 图注）是把新节点的**文本映射到结构空间**（`$\hat{s}_v$ is the new node's text mapped into the structural space`），而引言（第 78 行）说的是 `maps a topology-only structural encoder to a frozen text encoder`。请让这三处表述同一方向（例如 "we align topology-only embeddings and text with one closed-form orthogonal map"）。
- 🔴 不通过 **[L.3]** 并列结构不一致：“beats” 的宾语列表以一个完整分句结尾，第 87 行：`\method beats text cosine on all 16 public TAG configurations, a supervised MLP and bad-view SSL on every row, LEAP on every graph with or without text fusion, and its training-free Spectral-PPR variant trains 4 to 20 times faster than the tuned two-tower on the three larger graphs` → `\method beats text cosine on all 16 public TAG configurations, a supervised MLP and bad-view SSL on every row, and LEAP on every graph with or without text fusion; its training-free Spectral-PPR variant trains 4 to 20 times faster than the tuned two-tower model on the three larger graphs ...`

### 🟡 警告

- 🟡 警告 **[L.3]** 首字母缩写与其展开式不符，第 78 和 223 行：`Platonic Graph Alignment (\method)`，而 `\newcommand{\method}{PGJ\xspace}`（第 35 行）。"PGJ" 读起来像 Platonic Graph JEPA。要么按此展开，要么更改缩写（例如 PGA）。
- 🟡 警告 **[L.3]** 缺少名词（"two-tower" 被当作名词使用；摘要写的是 "tuned two-tower model"），第 87 行：`than the tuned two-tower on the three larger graphs` → `than the tuned two-tower model on the three larger graphs`。
- 🟡 警告 **[L.3]** 摘要中难以解析的 "and ... and" 连锁，第 67 行：`on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ.` → `on arXiv, a text-plus-popularity score, LEAP fused with text, and DEAL fused with text all beat PGJ.` 另外，这里的 "arXiv" 与两句之前的 `ogbn-arxiv` 应统一使用一个名称。
- 🟡 警告 **[L.3]** 句子负担过重，附加了三个读起来像列表的限定语，第 67 行：`beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives and when each new node ranks all observed nodes, and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20.` → 例如 `beats the best constant mixing weight on five text-attributed graphs, including with degree-matched negatives and when each new node ranks all observed nodes. It also wins on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20.`
- 🟡 警告 **[L.3]** 缺少 "of"，且分句以数字开头，第 91 行：`3.1\% paired anchors suffice to beat text cosine on WikiCS` → `paired anchors for only 3.1\% of nodes suffice to beat text cosine on WikiCS`。
- 🟡 警告 **[L.3]** 语法主语错误（"$w(0)=0$ falls back"），第 183 行：`When $d_u = 0$, $w(0) = 0$ falls back to calibrated text similarity;` → `When $d_u = 0$, $w(0) = 0$ and the score falls back to calibrated text similarity;`
- 🟡 警告 **[L.3]** 缺少冠词/名词，第 203 行：`While population $P^\star(F) = F^\top K_S F$ is automatically symmetric` → `While the population optimum $P^\star(F) = F^\top K_S F$ is automatically symmetric`。
- 🟡 警告 **[L.3]** 缺少冠词，第 210 行：`We solve anchor ridge regression` → `We solve the anchor ridge regression`。
- 🟡 警告 **[L.3]** 缺少 "respectively"，导致两个数字与两个定理对应不上，第 164 行：`with median empirical-to-bound ratios of 0.042 and 0.835.` → `with median empirical-to-bound ratios of 0.042 and 0.835, respectively.`
- 🟡 警告 **[L.3]** 由两个人名构成的专有名词在 LaTeX 中需要用 en dash：`Davis-Kahan bound`（第 160 行，图 2 图注）→ `Davis--Kahan bound`；`Epps-Pulley regularization`（第 78 行）和 `Epps-Pulley SIGReg anti-collapse loss`（第 194 行）→ `Epps--Pulley`。
- 🟡 警告 **[L.3]** 数学笔误：定理 1 中变量不一致，第 106 行：`$Q^\star f_T^\star(x) = f_S^\star(u)$ for every node rendering state $z$` 混用了 $x$、$u$ 和 $z$，且未说明它们之间的联系。→ `$Q^\star f_T^\star(x_u) = f_S^\star(u)$ for every node $u$`（或者对双方都在潜在状态 $z$ 上陈述该恒等式）。
- 🟡 警告 **[L.3]** 数学笔误：下标 $k$ 只选出了单个特征值，而本意是前 $k$ 个特征值的逐坐标向量，第 191 行：`V_{u,k} \odot |\tilde{\lambda}_k|^{1/2}` → 例如 `(V_k)_{u} \odot |\tilde{\boldsymbol\lambda}_{1:k}|^{1/2}`（并定义行记号）。
- 🟡 警告 **[L.3]** 本范围内的符号冲突：$d$ 既是现有节点的度（`$w = d/(d+\tau_0)$`，第 67、74 行），又是文本维度（`$f_T(x_u) \in \mathbb{R}^d$`，第 169 行；`$d = 300$`，第 208 行）；$M$ 既是潜在状态的数量（`$M$ relational states`，第 98 行），又是 SIGReg 方向的数量（`onto $M$ random unit directions`，第 194 行）；$\lambda$ 既是特征值，又是岭回归惩罚（`$W_\lambda$`，第 212 行），还是 SIGReg 权重（`+ \lambda \, \mathcal{L}_{\mathrm{SIGReg}}`，第 203 行）；$D$ 既是 `$\mathrm{diag}(p)$`（第 98 行），又是 `$(D + \tau I)^{-1/2}$` 中的度矩阵（第 191 行）。至少应重命名度 $d$ 与文本维度 $d$（摘要/引言可以像正文一样使用 $d_u$）。

### 🔵 信息

- 🔵 信息 **[L.3]** 重复定义的首字母缩写大小写不一致：`personalized PageRank (PPR)`（第 78 行）与 `Personalized PageRank (PPR)`（第 98 行）。只定义一次，统一大小写。同样，`Generalized Cross-Validation (GCV)` 在第 78 行定义，又在第 214 行再次定义。
- 🔵 信息 **[L.3]** `SIGReg` 在图 1 图注中首次使用时未定义（`trained with uniform-node SIGReg`，第 83 行）；引言正文称其为 `uniform-node Epps-Pulley regularization`，而 Method 称为 `Uniform-marginal neural SIGReg-JEPA`。建议统一用一个名称（"uniform-node" 或 "uniform-marginal"）。
- 🔵 信息 **[L.3]** `we define $F_m = D^{1/2} H_m$` 中的 `$H_m$`（第 100 行）和 `\sum_{i=1}^{r}` 中的 `$r$`（第 216 行）没有定义（想必分别是堆叠 $h_m(z)$ 的矩阵，以及 $T_{\mathcal{A}}$ 的秩）。
- 🔵 信息 **[L.3]** 缺少冠词（次要）：`this gap between idealized $D$ and walk marginals`（第 100 行）→ `between the idealized $D$ and the walk marginals`；`bad-view SSL drops world-explained fraction $\rho$`（第 160 行）→ `drops the world-explained fraction $\rho$`；`alternating updates of encoder and predictor`（第 203 行）→ `of the encoder and the predictor`；`solve $W_{\lambda^\star}$`（第 229 行）→ `solve for $W_{\lambda^\star}$`。
- 🔵 信息 **[L.3]** 动词选择奇怪：`Real frozen embeddings span anisotropic FastText averages ($d = 300$) and sparse bag-of-words vectors`（第 208 行）→ `range from anisotropic FastText averages ... to sparse bag-of-words vectors`；`halves compute with exact numerical equivalence`（第 200 行）→ `halves the computation without changing the result`；`discards fine-grained lexical detail on 4096-dimensional text encoders`（第 174 行）→ `from 4096-dimensional text encoders`；`the uniform non-isolated node marginal $D_T$ aligned in Section~\ref{sec:alignment}`（第 200 行）→ `used for alignment in Section~...`。
- 🔵 信息 **[L.3]** `via its polar Singular Value Decomposition (SVD) factor $Q = U_W V_W^\top$`（第 218 行）读起来别扭 → `via its polar factor $Q = U_W V_W^\top$ from the Singular Value Decomposition (SVD)`。
- 🔵 信息 **[L.3]** 独立公式末尾没有标点：定理 3(1) 中的 `\[ \min_{F^\top F = I_k} ... \]`（第 140–142 行）因句子仍在继续而没有问题，定理 3(2) 中的公式 (3)（第 146 行）后接 `admits`（同样没有问题）。无需修改；记录为已检查。
- 🔵 信息 **[L.3]** 引言第 87 行写 `43 to 59 times faster than LEAP on all six graphs`，而同一段谈到的是 `five Text-Attributed Graphs`（六个大概包含 ogbn-arxiv）。这不是语法错误，但读者可能把它当成笔误；建议写成 "all six graphs, including ogbn-arxiv"。

### 🟢 通过

- 🟢 通过 **[L.3]** 本范围内没有重复词，没有缩写形式（第 2 阶段结果已通过阅读再次核对）。
- 🟢 通过 **[L.3]** 本范围内每个 `\ref`/`\cite` 前都根据情况加了 `~`，或在 `\citep` 前留有空格（`Section~\ref`、`Figure~\ref`、`Table~\ref`、`Appendix~\ref`、`Sections~\ref{sec:encoders} and~\ref{sec:alignment}`）；未发现标点前的多余空格。
- 🟢 通过 **[L.3]** `\method` 使用 `\xspace` 定义（第 35 行），因此 `\method scores`、`\method beats` 和 `\method's` 能正确排版。
- 🟢 通过 **[L.3]** 本范围内所有公式的花括号和数学定界符均成对（`\left[ ... \right]`、`\Big( ... \Big)^2`、`\bigl( ... \bigr)^{-1}`、`\big( ... \big)`）；第 2 阶段词典检查所标出的词（如 `eigenspace`、`equivariance`、`row-orthonormal`、`pre-polar`、`bilevel`）拼写正确。


## B06 — L.3 语法、拼写、笔误（第 2 部分）

范围：`paper/main.tex` 第 235–513 行（从 `\section{Empirical Studies}` 到 `\end{document}`），仅检查正文；图表标题已跳过（由另一位审阅者负责）。通过 `\input` 引入的表格未检查（它们是浮动体）。我逐句阅读了源文件；没有 PDF。

对该范围的机械检查：大括号平衡（净值 0），`$` 平衡，每个 `\ref` 前都有 `~`（`Table~`、`Section~`、`Appendix~`、`Theorem~`），`,.;:)` 之前没有多余空格，且 `\method` 为 `PGJ\xspace`，因此 `\method uses` 等能正确渲染出空格。第 2 阶段未发现重复词，我确认该范围内也没有。

### 🔴 不通过

- 🔴 FAIL **[L.3]** 逗号连接句（第 366 行）：`(0.263, 0.198, and 0.255; Table~\ref{tab:alignment_ablation}), Table~\ref{tab:webkb_signed} isolates the signed operator:`。这是两个独立分句被逗号连接。开头分句还有悬垂分词（`Comparing structure-only scores, the current pipeline improves`：做比较的并不是流水线）。修改：`Comparing structure-only scores alone, the current pipeline is 19\% to 34\% better than the earlier one (0.263, 0.198, and 0.255; Table~\ref{tab:alignment_ablation}). Table~\ref{tab:webkb_signed} isolates the signed operator: ...`

### 🟡 警告

- 🟡 WARN **[L.3]** 悬垂修饰语（第 263 行）：`Trained to match short Wikipedia sentences against visual photographs rather than citations or hyperlinks, its Mutual-10NN alignment drops to 0.074 to 0.168.` 被训练的是编码器，而不是对齐结果。`visual photographs` 冗余，`drops to 0.074 to 0.168` 别扭。修改：`Because it was trained to match short Wikipedia sentences against photographs rather than citations or hyperlinks, its Mutual-10NN alignment is only 0.074 to 0.168.`
- 🟡 WARN **[L.3]** 悬垂分词（第 244 行）：`Each positive cold-start test edge is ranked against 500 strictly filtered non-neighbor candidates (100 on WebKB), reporting Mean Reciprocal Rank (MRR), Hits@10, and matched 1:1 ROC-AUC.` 边本身不会"报告"任何东西。修改：`... (100 on WebKB), and we report Mean Reciprocal Rank (MRR), Hits@10, and matched 1:1 ROC-AUC.` MRR 已在摘要中定义（第 87 行），因此只写 `MRR` 也可以。
- 🟡 WARN **[L.3]** 复合形容词缺少连字符（第 246 行）：`Cold-Brew style structural imputation`。修改：`Cold-Brew-style structural imputation`。
- 🟡 WARN **[L.3]** 句法有歧义："excluding zero" 读起来像是修饰 "new nodes"（第 280 行）：`with 95\% bootstrap intervals that resample whole new nodes excluding zero`。修改：`with 95\% bootstrap intervals (resampling whole new nodes) that exclude zero`。
- 🟡 WARN **[L.3]** 句子无法顺畅解析，因为损失幅度和失败情形出现在持平数之后（第 292 行）：`it wins in 2 of 10 graph and negative-set combinations, both with degree-matched negatives on Cora and CiteSeer, ties in 4 and loses in 4, by 0.015 to 0.047: with random negatives on PubMed, WikiCS and BookHis, and with degree-matched negatives on BookHis.` 修改：`it wins in 2 of 10 graph and negative-set combinations (both with degree-matched negatives, on Cora and CiteSeer), ties in 4 and loses in 4. The losses, by 0.015 to 0.047, are with random negatives on PubMed, WikiCS and BookHis and with degree-matched negatives on BookHis.`
- 🟡 WARN **[L.3]** 三项并列分句使用逗号连接（第 300 行）：`The gate again does not help LEAP, it helps DEAL ($+0.055$ random, $+0.014$ matched over a constant weight), and for the two-tower model it no longer beats`。修改：`The gate again does not help LEAP; it helps DEAL (...); and for the two-tower model it no longer beats ...`
- 🟡 WARN **[L.3]** 复合形容词被当作名词使用（第 304 行）：`the two-tower's selected setting takes 125\,s`。修改：`the two-tower model's selected setting takes 125\,s`。
- 🟡 WARN **[L.3]** 专有名词前误用冠词（第 286 行）：`both with degree-matched negatives on the dense WikiCS and BookHis`。修改：`both with degree-matched negatives on the dense graphs WikiCS and BookHis`。
- 🟡 WARN **[L.3]** 引导短语后缺少逗号，导致 "CiteSeer too few" 连在一起（第 320 行）：`On Cora and CiteSeer too few observed nodes have degree close to the largest hubs`。修改：`On Cora and CiteSeer, too few observed nodes have a degree close to that of the largest hubs`。
- 🟡 WARN **[L.3]** 缺少 "respectively"（第 334 行）：`which contribute only three and two text encoders.` 修改：`which contribute only three and two text encoders, respectively.`
- 🟡 WARN **[L.3]** 比较对象缺少中心词（第 374 行）：`$Q_{\mathrm{src}}$ scores within 0.003 MRR of the top 64 principal directions of the source text, which use no edges, on four pairs`。方向本身不会得分。修改：`$Q_{\mathrm{src}}$ scores within 0.003 MRR of a projection onto the top 64 principal directions of the source text (which uses no edges) on four pairs`。
- 🟡 WARN **[L.3]** 缺少 "for"（第 394 行）：`fused scoring reaches 0.057 MRR versus 0.054 text cosine`。修改：`fused scoring reaches 0.057 MRR versus 0.054 for text cosine`。
- 🟡 WARN **[L.3]** 逗号别扭（第 399 行）：`On the one chronological split, of ogbn-arxiv, gated \method trails`。修改：`On the one chronological split (ogbn-arxiv), gated \method trails`。
- 🟡 WARN **[L.3]** 列表不平行：一个名词短语后接两个动名词（第 401 行）：`three open directions: incremental spectral or stochastic updates for incorporating newly accumulated edges ..., initializing warm-start pairwise link predictors ..., and extending Theorem~\ref{thm:heterophily}`。修改：`three open directions: updating the encoder incrementally (spectrally or stochastically) as a cold-start node accumulates edges, initializing warm-start pairwise link predictors ..., and extending Theorem~\ref{thm:heterophily} ...`
- 🟡 WARN **[L.3]** 缺少冠词（第 441 行）：`drawn independently from marginal $p$`。修改：`drawn independently from the marginal $p$`。第 454 行有同样的问题：`with independent nuisance marginal $\pi_\nu$` → `with an independent nuisance marginal $\pi_\nu$`，以及 `has normalized operator $K_\nu = ...` → `has the normalized operator $K_\nu = ...`。
- 🟡 WARN **[L.3]** 缺少冠词（第 467 行）：`is strictly convex quadratic in $P$`。修改：`is a strictly convex quadratic in $P$`。
- 🟡 WARN **[L.3]** "Together" 悬垂且缺少逗号（第 475 行）：`Together, every maximizer spans a $K_S$-invariant subspace attaining the $k$ largest magnitudes $|\lambda_i|$, for example $\mathrm{span}(V_{|k|})$.` 修改：`Together, these conditions imply that every maximizer spans a $K_S$-invariant subspace attaining the $k$ largest magnitudes $|\lambda_i|$, for example, $\mathrm{span}(V_{|k|})$.`
- 🟡 WARN **[L.3]** 动词不平行："we sample ... batch size 2048, and Adam"（第 490 行）：`we sample geometric PPR random-walk positive pairs with continuation probability $\alpha = 0.85$ (maximum length 8), batch size 2048, and Adam with cosine learning-rate decay`。修改：`we sample geometric PPR random-walk positive pairs with continuation probability $\alpha = 0.85$ (maximum length 8) and train with batch size 2048 and Adam with cosine learning-rate decay ...`。同一句话把 `($M = 128$ slices)` 重复了三次；修改：`Training runs for 120 epochs on Cora, CiteSeer, and WikiCS, 140 on PubMed, and 100 on 41.6k-node BookHis, all with $M = 128$ slices, ...`
- 🟡 WARN **[L.3]** `$T_{\mathcal{A}}$` 在引入之前就被使用，且修饰语 "each in closed form" 位置不当（第 493 行）：`where $\bar{\sigma}^2$ is the mean nonzero squared singular value of $T_{\mathcal{A}}$, each in closed form via exact primal ($d \times d$) or dual ($m \times m$) Gram eigendecomposition of centered $\ell_2$-normalized anchor text $T_{\mathcal{A}}$`。修改：先引入锚点文本：`Let $T_{\mathcal{A}}$ be the centered, $\ell_2$-normalized anchor text. We evaluate 49 log-spaced ridge penalties $\lambda \in [...]$, where $\bar{\sigma}^2$ is the mean nonzero squared singular value of $T_{\mathcal{A}}$, each solved in closed form via exact primal ($d \times d$) or dual ($m \times m$) Gram eigendecomposition, ...`
- 🟡 WARN **[L.3]** 两个数学组并排，读起来像 `L = 100 k-means++`（第 496 行）：`into $L = 100$ $k$-means++ landmarks`。修改：`into $L = 100$ landmarks found by $k$-means++`。
- 🟡 WARN **[L.3]** 主语是方法而不是它的得分（第 502 行）：`LEAP is z-scored on random validation pairs before fusion, like \method's scores.` 修改：`LEAP's scores are z-scored on random validation pairs before fusion, like \method's.`（内容备注，供可靠性审阅者而非 L.3 参考：第 493 行说 \method 的校准矩来自 $V_{\mathrm{obs}}$ 内部的配对，而不是验证配对，因此 "like" 可能不准确。）
- 🟡 WARN **[L.3]** 专有名词拼写（第 487 行）：`the HuggingFace \texttt{Graph-COM/Text-Attributed-Graphs} release`。官方拼写为 `Hugging Face`。第 487 行还缺少一个冠词：`(maximum 64 tokens, without pooling layer)` → `(maximum 64 tokens, without the pooling layer)`。
- 🟡 WARN **[L.3]** 两人姓名之间的连接符不一致：第 500 行是 `Kullback--Leibler`（en dash），但其他连接两位人名的写法用连字符：`Entropic Gromov-Wasserstein`（第 359、496 行）、`Eckart-Young theorem`（第 458 行）、`Epps-Pulley`（第 490 行，以及相关工作中的第 388 行）。修改：统一使用 en dash：`Gromov--Wasserstein`、`Eckart--Young`、`Epps--Pulley`（以及第 160 行图注中的 `Davis--Kahan`，该处由另一位审阅者负责）。`Sinkhorn-Procrustes` 连接的是人名和方法名，两种写法都可以，只需保持一致。

### 🔵 信息

- 🔵 INFO **[L.3]** 源文件中的数字格式混用：`3{,}000`、`10{,}000`、`369{,}033`、`1{,}684`，对比 `2,708 nodes, 5,278 undirected edges`（第 242 行）、`up to 5,000 random non-isolated pairs`（第 493 行）和 `$d = 1703 \gg m \approx 130$`（第 366 行）。文本模式下逗号的位置两种写法渲染都没问题。只有 `1703` 破坏了千位分隔符的风格（应为 `1{,}703`）。
- 🔵 INFO **[L.3]** 标题中硬编码了定理编号（第 414 行）：`\section{Complete Proofs of Theorems 1, 2, and 3}`。请使用 `Theorems~\ref{thm:align}, \ref{thm:coldstart}, and \ref{thm:heterophily}`，这样定理重新编号时数字仍然正确。
- 🔵 INFO **[L.3]** 该范围内的符号重载：`$M$` 既是潜在状态数（第 423 行，`\mathbb{R}^{M \times k}`），又是 SIGReg 切片数（第 490 行，`$M = 128$ slices`）。`$m$` 既是模态索引（第 419 行，`$m \in \{S, T\}$`），又是锚点数（第 357、493、509 行）。`$\lambda$` 既是特征值，又是 SIGReg 权重（第 203 行）和岭惩罚（第 493 行）。`$\sigma$` 既是奇异值（第 493 行，`$\bar{\sigma}^2$`），又是 sigmoid（第 500 行，`$1/\sigma(\text{shortest-path length})$`）。`$K$` 既是 LEAP 的锚点数（第 500 行），又是核 `$K_S, K_T$`。每处在上下文中都清楚，但重命名切片数和 LEAP 锚点数可以消除最严重的冲突。
- 🔵 INFO **[L.3]** 残差在同一句话内变换了符号（第 433 行）：`applied to the residual $(K_T - K_S) V_S$, then gives ... \| (K_S - K_T) V_S \|_F`。两个范数相等；统一使用一种顺序读起来更清爽。
- 🔵 INFO **[L.3]** `Kullback--Leibler (KL) term`（第 500 行）定义了缩写 KL，但之后再未使用。可以删去。
- 🔵 INFO **[L.3]** `For symmetric Bilevel SIGReg + $P^\star(Z)$`（第 490 行）把 "Bilevel" 首字母大写，但第 366 行是 `symmetric neural bilevel`。请改为小写。
- 🔵 INFO **[L.3]** `Hard PCA subspace truncation ... degrades WebKB MRR below unwhitened Stiefel`（第 509 行）缺少名词。建议改为 `below unwhitened Stiefel alignment`。
- 🔵 INFO（一致性问题，非语法）：第 394 行说无配对对齐 `requires a small anchor set ($m \approx r$)`，但第 357 行设 `$r = \max(8, \lfloor m/2 \rfloor)$`，在 $m = 16$ 时给出 $m = 2r$。可考虑写成 `$m = O(r)$`。第 487 行说 `All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits`，但 ogbn-arxiv 的运行（第 296 行）使用的是按时间划分。可考虑改为 `All random-split experiments`。

### 🟢 通过

- 🟢 PASS **[L.3]** 该范围内没有拼写错误的单词。第 2 阶段词典未命中的词（例如 `bilevel`、`eigenspace`、`perceptron`、`transductive`、`reimplement`、`row-orthonormal`）都是正确的技术术语。
- 🟢 PASS **[L.3]** 第 235–513 行没有重复词，没有不平衡的大括号或 `$`，`\ref`/`\citet` 之前没有缺失 `~`，标点之前没有多余空格。
- 🟢 PASS **[L.3]** `\method`（`PGJ\xspace`）在该范围内的每处使用都能正确生成空格（`\method uses`、`\method beats`、`\method's` 等）。
- 🟢 PASS **[L.3]** 该范围内的小节和段落标题语法正确，且标题大小写一致。


## B07：图表标题（L.3）、缩略形式（L.8）、e.g./i.e.（L.10、F.1）

范围：`paper/main.tex` 中全部 5 个图标题和算法标题，`paper/tables/*.tex` 中全部 15 个表标题，以及用于 L.8 和 L.10 的全文。我逐词阅读了每个标题，并对照表格单元格核对其论断；由于没有编译后的 PDF，图则对照 `paper/figs/` 中的 PNG。除非指明表格文件，行号均指 main.tex。

### L.3：标题

#### 图 1（`fig:teaser`，第 83 行）
- 🟡 WARN L.3："The gate is the paper's main contribution: it beats a constant mixing weight on every graph we test and also improves supervised structural scores"。论文自身与此矛盾。对于 LEAP，门控并不优于常数权重（第 292 行："For LEAP the degree gate does not carry over"）。在 ogbn-arxiv 上，只有在放宽 τ0 网格之后它才优于常数权重，而 arXiv 上的双塔模型是 0.584 对 0.586。修改："it beats a constant mixing weight for both of our encoders on all five random-split graphs and also improves two supervised structural scores (the two-tower model and DEAL), though not LEAP"。
- 🟢 PASS L.3：语法没问题，面板内容与图一致：编码器框写着 "JEPA or Spectral-PPR"，结构得分是 ⟨P_S s_u, Q t_v⟩，(b) 绘制的是权重对度的曲线。
- 🔵 INFO L.3：面板 (b) 画了 τ0 = 1.5、3 和 8 的曲线，标题从未说明细曲线和粗曲线分别是什么。可以加上 "curves for τ0 ∈ {1.5, 3, 8}"。

#### 图 2（`fig:theory`，第 160 行）
- 🟡 WARN L.3："bad-view SSL drops world-explained fraction $\rho$ once retention $\beta > \lambda_k = 0.135$"。有两个问题。
  - 语法：缺少冠词。修改："bad-view SSL's world-explained fraction $\rho$ drops once …"。
  - 图：在面板 (b) 中，橙色阶跃画在 β ≈ 0.10 处，位于 0.135 的虚线阈值线左侧。这很可能是阶梯图 drawstyle 的伪影，但图与标题相矛盾。请重绘使下降发生在阈值处，或标出采样的 β 值。
- 🔵 INFO L.3：面板 (b) 在 β ≈ 0.75 附近还有第二次下降，从 0.75 降到 0.25。标题和正文都没有提到。
- 🟢 PASS L.3：(a) 和 (c) 与图一致：0/285 次违反，文本余弦 0.393，恒等 0.499，带符号 0.685，双层 0.711（h = 0.05）。

#### 图 3（`fig:main_bars`，第 253 行）
- 🔴 FAIL L.3："structure alone trails text cosine on the sparse citation graphs"。PubMed 是引文图，而面板 (a) 使用 PubMed（RoBERTa），其中结构柱（0.391）高于文本余弦（0.377），与表 1 一致。修改："structure alone trails text cosine on Cora and CiteSeer"。
- 🟡 WARN L.3："so the gain comes from the fusion rule"。正文只声称 "Most of \method's gain … therefore comes from degree-adaptive fusion"（第 272 行）。修改："so most of the gain comes from the fusion rule"。
- 🟡 WARN L.3："(c) … signed structure with fusion against text cosine and the earlier, unregularized pipeline"。面板 (c) 还显示了 "Bilevel P*, fused" 柱，标题漏掉了。加上 "and the bilevel $P^\star$ variant"。
- 🔵 INFO L.3：图中标签写 "OpenAI-3"，而正文和表格写 "OpenAI emb-3"（F.1）。

#### 图 4（`fig:alignment_law`，第 330 行）
- 🟡 WARN L.3："20 dataset-encoder pairs across five text-attributed graphs including Platonic-Wiki-BERT"。按现在的写法，这些图包括 Platonic-Wiki-BERT，而它是一个文本编码器。修改："20 dataset-encoder pairs (including Platonic-Wiki-BERT) across five text-attributed graphs"。
- 🟢 PASS L.3：计数吻合：60 = 20 对 × 3 个结构编码器，不含 BadView 时 n = 40。三角形在图例中是 BadView-SSL。
- 🔵 INFO F.1：此处写 "three seeds"，而其他所有标题都写 "3 seeds"。

#### 图 5（`fig:anchors`，第 353 行）
- 🟡 WARN L.3："Unpaired alignment ($m = 0$) exhibits rotational symmetry ambiguity"。正文说失败的原因是 "discrete sign and reflection flips"（第 359 行）。请使用相同措辞，例如 "remains ambiguous up to sign and reflection flips"。
- 🟡 WARN L.3："raise ROC-AUC from chance (0.50) to 0.70 to 0.75"。两个 "to" 读起来别扭。修改："to between 0.70 and 0.75"。此外，在 m = 0 时绘出的 ROC-AUC 约为 0.53 至 0.56，而不是 0.50。标题也从未说明误差条表示什么，或基于多少个种子。
- 🔵 INFO L.3：标题没有说明面板 (b) 使用哪些图和编码器（WikiCS LLM2Vec、Cora OpenAI emb-3 和 Cora SBERT）；只有图例说明了。

#### 算法 1（第 223 行）
- 🟡 WARN L.3："Platonic Graph Alignment (\method)"，而该宏展开为 "PGJ"。缩写与名称不符，按名称应为 "PGA"。要么重命名方法，要么更改缩写。第 78 行有同样的展开。

#### 表 1（`tab1_main.tex`）
- 🟡 WARN L.3："structure-only scores trail text cosine on every public Cora and CiteSeer row and on PubMed SBERT"。这个列表不完整：在 PubMed RoBERTa 上，Spectral-PPR 仅结构得分为 0.338，低于文本余弦的 0.377。修改："… on PubMed SBERT, and for Spectral-PPR on PubMed RoBERTa"。标题也从未说明 "public" 的含义（即不含 Platonic-Wiki-BERT 行）。
- 🟢 PASS L.3：其他论断与单元格吻合。较好的融合得分在每一行都优于文本余弦、Sup-MLP 和 BadView。两种融合变体中最小的差距是 0.045，即 CiteSeer SBERT 上的 Spectral-PPR（0.483 − 0.438）。
- 🔵 INFO F.1：标题说 "the supervised MLP"，列名是 "Sup-MLP"，正文是 "Sup-MLP-Link"。

#### 表 2（`tab2_heterophilic.tex`）
- 🟡 WARN L.3：标题从未说明 "±" 值是什么（种子间标准差），列标题 "Dataset (hom.)" 也没有解释 "hom." 表示同配性（homophily）。加上 "mean ± std; hom. = edge homophily"。
- 🟢 PASS L.3：每个数字都与单元格吻合：39% 至 69%（0.304/0.217、0.232/0.167、0.322/0.191）、19% 至 34%（对照表 5）、以及 0.615 → 0.819 / 0.835。
- 🔵 INFO F.1："New-to-Existing" 在此处首字母大写，而在表 1 中写作 "new-to-existing"。表中写 "Amazon"，标题写 "Amazon-ratings"。

#### 表 3（`tab3_cross_graph.tex`）
- 🟡 WARN L.3："Text cosine, raw or centered, beats both structure-fitted maps on every pair"。在 Cora 到 WikiCS 上，原始余弦（0.224）低于 $Q_{\mathrm{tgt}}$（0.226）；只有中心化余弦优于它。修改："The better of raw and centered text cosine beats …"。
- 🟢 PASS L.3：Ret. 列在全部六行上都等于 $Q_{\mathrm{src}}/Q_{\mathrm{tgt}}$。

#### 表 4（`tab4_badview_factorial.tex`）
- 🟡 WARN L.3："Under the bad view, EmbTable has no message passing, so it never observes edges during training."  无论哪种视图，EmbTable 都没有消息传递；只有在坏视图下它才从未见过边。修改："EmbTable has no message passing, so under the bad view it never observes edges during training."
- 🔵 INFO L.3：标题说 "mean $\pm$ std"，但 AUC 列只显示均值。这些列写 "AUC"，而其他表写 "ROC-AUC"。

#### 表 5（`tab5_v2_ablation.tex`）
- 🟡 WARN L.3：标题没有指明结构编码器。Cora（0.255）和 WikiCS（0.412）的值与表 1 中的 Spectral-PPR 一致，而不是 SIGReg-JEPA。加上 "Spectral-PPR structure"。
- 🟡 WARN F.1："(0.181 vs.\ 0.241)" 是论文中唯一的 "vs."；其他地方都写 "versus"。
- 🟢 PASS L.3："best on three of six" 和 "within 0.011 of the best on the other three" 两个论断都核对无误。

#### 表 6（`tab6_two_tower.tex`）
- 🟡 WARN L.3："with $\tau_0$ chosen on validation from the same grid"。"The same grid" 在标题中没有先行词。修改："from \method's grid {0.1, …, 20}"。
- 🟢 PASS L.3：标 ∗ 的值与表 1 一致，"within 0.014" 成立（最大差距 0.013）。

#### 表 7（`tab7_cost.tex`）
- 🟡 WARN L.3："SIGReg-JEPA trains longer on PubMed and BookHis, as in Table~\ref{tab:main_results}."  表 1 没有显示训练时长；轮数在附录 B 中。修改："… with the settings of Appendix~\ref{app:details}"。
- 🟢 PASS L.3：标题其余部分与表格吻合。LEAP 的 "1{,}000 epochs" 等于 40 个检查点 × 25 轮，搜索规模（8 和 12）正确，并且 Spectral-PPR 没有参数行。

#### 表 8（`tab8_degree_breakdown.tex`）
- 🟡 WARN L.3："Table~\ref{tab:degree_matched} traces this to mixing differently weighted candidates"。表 9 没有度分桶；各分桶的匹配结果只出现在正文中（第 318 行）。修改："Section~\ref{sec:degree} traces this …"。
- 🟡 WARN L.3："Table~\ref{tab:main_results} splits"。总体数值与表 1 不同且没有解释：PubMed 融合在此为 0.455，在表 1 为 0.472；结构得分为 0.352 对 0.362。请说明这是单独的一次运行。
- 🟢 PASS L.3：占比行加起来约为 100%，交叉点度数（4、4、8、16）与单元格吻合。

#### 表 9（`tab9_degree_matched.tex`）
- 🟡 WARN L.3："drawn from the at least 300 observed nodes whose observed degree is closest to $u$'s" 不合语法。修改："drawn from the 300 or more observed nodes whose degree is closest to $d_u$"。
- 🟡 WARN L.3：只有匹配设置的 Fused 值加粗，但随机设置的 Fused 值在每一行也都是最好的，而且标题没有说明粗体的含义。

#### 表 10（`tab10_gate_ablation.tex`）
- 🟡 WARN L.3：标题从未给出 τ0 网格，但第 296 行说 "With the grid of Table~\ref{tab:gate_ablation}"。加上 "τ0 ∈ {0.1, 0.5, 1.5, 3, 8, 20}"。
- 🟡 WARN L.3："A fixed weight with a popularity prior beats the gate in 2 of 20"。另有三个单元格中它在数值上也高于门控（WikiCS Spectral-PPR 匹配 0.601 > 0.599，BookHis SIGReg-JEPA 0.496 > 0.493，BookHis Spectral-PPR 0.521 > 0.518）。请说明 "beats" 指自助法区间不含零。
- 🟡 WARN L.3："adding the same prior to the gate beats it in 18 of 20 and ties in 2"。"It" 有歧义。若理解为 "the gate"，则该论断为假，因为 CiteSeer SIGReg-JEPA 随机从 0.483 降到 0.481。修改："the gate with the same prior beats the fixed weight with the prior in 18 of 20 and ties in 2"。
- 🔵 INFO L.3：两个 "+ prior" 表头只靠位置区分。可考虑 "Fixed $w$ + prior" 和 "Gate + prior"。

#### 表 11（`tab11_webkb_signed.tex`）
- 🟡 WARN L.3："on all three graphs, in 11 of 15 seed-level comparisons" 用一个光秃秃的逗号连接了两个事实。修改："on all three graphs and in 11 of 15 seed-level comparisons"。
- 🟡 WARN L.3：带符号（\method）行与表 2 和表 5 不符。融合 MRR 在此为 0.306 / 0.226，在表 2 为 0.304 / 0.232；仅结构得分在此为 0.195 / 0.249，在表 5 为 0.198 / 0.255。第 366 行的正文两组数字都用了。请在标题中说明这是单独的一次运行。
- 🔵 INFO L.3："every row uses GCV-Ridge-Polar alignment" 也涵盖了文本余弦行，而该行既不使用对齐也不使用融合。标题中关于 ROC-AUC 的论断无法从表中核对。

#### 表 12（`tab12_deal.tex`）
- 🟡 WARN L.3："The last two columns are \method's fused scores."  有两个列组，所以 SIGReg 和 Spectral 各出现两次。修改："The SIGReg and Spectral columns are …"（表 14 同样适用该修改）。
- 🟡 WARN L.3：CiteSeer 上 Spectral-PPR 的值（随机 0.478，匹配 0.665）与表 1、10 和 13（0.483、0.667）以及表 14（0.482、0.667）不同。请使数值一致，或说明为何不同。

#### 表 13（`tab13_gate_candidates.tex`）
- 🟡 WARN L.3：列组表头 "Gate $-$ (full ranking)" 读起来像是门控减去完整排序。修改："Gate $-$ other rule (full ranking)"。
- 🟢 PASS L.3："all 30 random, matched and full-ranking cases" 和 "ties in 7 of 10" 都与 ∗ 标记吻合。

#### 表 14（`tab14_leap.tex`）
- 🟡 WARN L.3："The last two columns are \method's fused scores" 与表 12 存在同样的两个列组问题。
- 🟢 PASS L.3：+/− 标记与正文中的胜、平、负计数吻合（常规网格为 2/4/4，宽网格为 4/2/4）。

#### 表 15（`tab15_chrono_arxiv.tex`）
- 🔴 FAIL L.3："We run the baselines with random and degree-matched candidates only."  双塔行只有 Random 值；Matched 为 "--"。修改："We run DEAL and LEAP with random and degree-matched candidates and the two-tower model with random candidates only."
- 🟡 WARN L.3：表中有一行 "LEAP + gate$_{\text{wide}}$"，但标题只给出了 \method、DEAL 和双塔模型的网格。请说明 LEAP 的网格。
- 🟡 WARN L.3："100 of exactly the positive's degree"。正例是一条边，而不是一个节点。修改："… of exactly the degree of the positive's existing endpoint"，正如表 13 的表述。
- 🔵 INFO L.3："$\tau_0 \in [0.1, 500]$" 读起来像连续区间，但它是一个网格。标题把 "Prior" 首字母大写，而各行用 "+ prior"。

#### 所有表格和标题
- 🟡 WARN L.3：表 1–6、8–10 和 12–15 使用了粗体，没有任何标题说明它标记什么。从单元格看，它是每行或每个列组的最佳值。请为每个标题加上 "Bold: best per row (per negative set)" 或类似说明。
- 🟡 WARN F.1：两个人名之间用连字符连接（图 2 标题中的 "Davis-Kahan"，以及 "Epps-Pulley"、"Gromov-Wasserstein"、"Sinkhorn-Procrustes"、"Eckart-Young"），但 "Kullback--Leibler"（第 500 行）用的是 en dash。请统一一种风格；标准做法是 en dash。
- 🔵 INFO F.1：连续逗号（serial comma）的使用不一致。图 4 标题有 "datasets, encoders, and splits"，而表 6 标题有 "loss, width, learning rate and stopping epoch" 和 "PubMed, WikiCS and BookHis"。
- 🔵 INFO：一些数字在不同表之间略有差异。CiteSeer 上的匹配流行度在表 9 为 0.064，在表 10 为 0.065；匹配文本为 0.618 对 0.617；WikiCS 匹配融合为 0.560 对 0.563。

#### L.3 标题之外，核对表格时发现的问题
- 🔴 FAIL（正文与表格不符）："compares five alignment regularizers"（第 509 行）。表 5 有四行：Unwhitened Stiefel、AutoShrink、GCV-Ridge 和 GCV-Ridge-Polar。请改为 "four"，或补上缺失的一行。

### L.8：无缩略形式
- 🟢 PASS L.8：我在 main.tex 和所有表格文件中搜索了 n't、're、'll、've、'd、'm、it's、let's、that's、there's 和 what's，没有匹配。每个撇号都是所有格。这证实了第 2 阶段的结果。

### L.10 与 F.1：e.g. 和 i.e.
- 🟢 PASS L.10：正文、标题或附录中任何地方都没有 "e.g."、"i.e."、"eg."、"ie."、"etc." 或 "cf."。论文通篇写 "for example"（例如第 259、272 和 276 行），且始终用在 "for example" 的意义上，用法正确。
- 🟢 PASS F.1：没有这些缩写，因此不存在斜体一致性问题。这证实了第 2 阶段。

### 计数
🔴 3 · 🟡 33 · 🟢 15 · 🔵 13


## B08 语言（b）：L.7、L.9、F.1、F.2、F.3

检查的源文件：`paper/main.tex`（全部 513 行）和 `paper/tables/*.tex` 中的每个标题。没有 PDF，因此依据源文件判断。行号仅作辅助；每处引文都可以用 Ctrl+F 搜索。

### L.7 一致使用一般现在时

除相关工作外的每个部分都已检查。相关工作（第 376 至 388 行）对已有工作使用过去时（"conjectured"、"proved"、"introduced"、"aligned"），规则允许这样做。

- 🟡 WARN L.7："Matching also shows how much of the structural score's high-degree advantage was popularity"（第 4.4 节，第 320 行）。这句话以现在时开头，随后切换为过去时。修改："...high-degree advantage is popularity"。
- 🟡 WARN L.7："We tried two ways to make fused scores comparable across candidates"（第 322 行）。同一段中的结果用现在时报告（"recovers"、"falls"、"changes"）。修改："We test two ways..."。
- 🟡 WARN L.7："in repeated runs these cells varied by about 0.01 MRR"（第 344 行）。修改："these cells vary by about 0.01 MRR across repeated runs"。
- 🟡 WARN L.7："the view effect was sensitive to the initialization scale (with std 0.5, EmbGCN + BadView led EmbGCN + GoodView on WikiCS"（第 346 行）。修改："the view effect is sensitive to the initialization scale (with std 0.5, EmbGCN + BadView leads EmbGCN + GoodView..."。
- 🟡 WARN L.7："two per-degree recalibrations we tried did not raise overall MRR consistently"（局限性，第 399 行）。修改："two per-degree recalibrations (Section~\ref{sec:degree}) do not raise overall MRR consistently"。
- 🟡 WARN L.7（标题，tab12_deal.tex）："DEAL's selected training length was the longest in the grid on most splits"。修改："is the longest"。
- 🔵 INFO L.7："SIGReg-JEPA's settings were tuned earlier in development"（第 304 行）。这里的过去时是合理的，因为它描述的是过去的调参选择。保留。
- 🔵 INFO L.7："which the baselines were not given"（第 300 行）。这描述的是一项实验选择，可以接受。可选的现在时写法："which the baselines do not use"。
- 🔵 INFO L.7："an earlier, unregularized version of the pipeline, which used degree-weighted SIGReg and unregularized alignment"（附录 C，第 511 行）。合理：它描述的是较早的版本。
- 🔵 INFO L.7："we have not established what separates them"（第 292 行）。现在完成时没有问题。
- 🟢 PASS L.7：摘要、引言、理论分析、方法、实证研究其余部分、结论以及附录 A 和 B 都使用一般现在时。我也确认脚本的 PASS：除上述句子外，没有 "We + 过去时动词"。

### L.9 缩写在首次使用时展开

#### 来自 phase2_results.md 的脚本候选项，确认或否决

- 🔴 FAIL L.9（已确认）**MLP**：首次使用是 "a supervised MLP and bad-view SSL on every row"（引言，第 87 行）。它从未写成 "multilayer perceptron (MLP)"。第 246 行有 "a 2-layer multilayer perceptron trained with binary cross-entropy"，但没有把它与 "MLP" 联系起来，而 "Sup-MLP baseline"（第 174 行）出现在它之前。修改：在第 87 行写 "a supervised multilayer perceptron (MLP)"。
- 🔴 FAIL L.9（已确认）**SSL**：首次使用是同一句话，"a supervised MLP and bad-view SSL on every row"（第 87 行）。"Self-supervised learning (SSL)" 在任何地方都没有出现。第 76 行写了 "graph self-supervised methods"，但没有引入该缩写。修改：在第 76 行写 "graph self-supervised learning (SSL) methods such as DGI"。
- 🟡 WARN L.9（已确认）**SIGReg**：首次使用是 "trained with uniform-node SIGReg"（图 1 标题，第 83 行），没有引用也没有展开。全称在论文中从未出现。带引用的首次使用较晚："LeJEPA's Epps-Pulley SIGReg anti-collapse loss \citep{epps1983normality,balestriero2026prh}"（第 194 行）。修改：在第 78 行或第 83 行展开，例如 "Sketched Isotropic Gaussian Regularization (SIGReg)"，并加引用。
- 🟡 WARN L.9（已确认）**BCE**："loss (InfoNCE, or BCE with 3:1 random negatives)"（第 270 行）。"binary cross-entropy" 出现在第 246 行，但 "(BCE)" 从未附在其后。修改：在第 246 行写 "binary cross-entropy (BCE)"。
- 🟡 WARN L.9（已确认）**InfoNCE**："loss (InfoNCE, or BCE"（第 270 行），既无引用也无解释。修改：引用提出它的论文（van den Oord et al., 2018），或写 "the InfoNCE contrastive loss \citep{...}"。
- 🟡 WARN L.9（已确认）**EmbTable / EmbGCN / GoodView / BadView / AnonGCN**："Under these settings the EmbTable + GoodView cell reproduces the full SIGReg-JEPA trainer"（第 342 行）。正文使用了这些单元格名称却没有定义。"AnonGCN" 只出现在表 4 中。附录 B 给出了部分解释（"(EmbGCN and EmbTable)"，第 496 行）。修改：在 "crosses three architectures with both view types" 这句话中点明它们："AnonGCN (a GCN on the 7 anonymous features), EmbGCN (the same GCN on learnable per-node embeddings) and EmbTable (embeddings only), each with BadView or GoodView pairs"。
- 🔵 INFO L.9（作为缩写被否决）**GCV-Ridge-Polar**：GCV 在第 78 行已定义，但全名在引言中（"On heterophilic WebKB, GCV-Ridge-Polar alignment with degree-adaptive fusion"，第 91 行）出现在第 3.3 节解释它之前。可选：在引言中写 "our ridge-then-polar alignment"。
- 🔵 INFO L.9（被否决；它是论文的基线名称，在第 246 行解释）**BadView-SSL**：其 SSL 部分取决于上面的 SSL 修改。它首次使用于 "the BadView-SSL baseline of Section~\ref{sec:experiments}"（第 129 行），早于第 246 行的定义。这种前向引用可以接受。
- 🟢 已否决 **DEAL、LEAP**：两者都是方法名称，在正文首次使用时附有引用（"DEAL \citep{hao2020deal}"，第 76 行；"LEAP \citep{samy2025leap}"，第 87 行）。在摘要中它们没有引用，这对摘要来说是正常的（🔵 INFO）。
- 🟢 已否决 **JEPA**：在第 76 行定义，"Joint-Embedding Predictive Architectures (JEPAs)"。更早的命中来自 `\icmlkeywords`，那是元数据，不会被打印。
- 🟢 已否决 **PageRank、OpenAI、CiteSeer、PubMed、WikiCS、BookHis、WebKB**：专有名词和数据集名称。数据集在第 242 行有引用。一处缺口：WebKB 没有自己的引用（🔵 INFO，不属于本规则）。
- 🟢 已否决 **MRR**：在首次使用处定义，"(0.006 to 0.057 Mean Reciprocal Rank, MRR)"（第 87 行）。
- 🟢 已否决 **ROC-AUC**：在图 2 标题的首次使用处定义（"receiver operating characteristic area under the curve, ROC-AUC"，第 160 行），并在第 164 行再次定义。
- 🟢 已否决 **MSE**：在第 198 行定义，"mean squared error (MSE)"。
- 🟢 已否决 **RoBERTa、SBERT、LLM2Vec、BERT**（位于 Platonic-Wiki-BERT 内）：全都在第 246 行有引用。
- 🟢 已否决 **SIGReg-JEPA、PPR-walk**：由已定义的部分构成的名称。
- 🔵 INFO（作为缩写被否决）**FastText**："anisotropic FastText averages ($d = 300$)"（第 208 行）。它是工具名称，但 references.bib 中没有它的引用。请在首次使用处加上 Bojanowski et al.（2017）。

#### 脚本遗漏的问题

- 🟡 WARN L.9 / F.1 **PGJ 与其展开不符**："Platonic Graph Alignment (\method)"（第 78 行，以及算法标题 "Platonic Graph Alignment (\method)"，第 223 行）。PGJ 的字母与 P-G-A 不符。摘要仅将其引入为 "one closed-form orthogonal map (PGJ)"，所以摘要中的首次使用也没有全名。修改：使名称与字母一致（例如 "Platonic Graph JEPA (PGJ)"，或把缩写改为 PGA），并在摘要中给出全名。
- 🟡 WARN L.9 **std**："error bars show $\pm 1$ std"（图 4 标题，第 253 行）和 "with std 0.5"（正文，第 346 行）。它从未被展开，而正文其他地方写的是 "seed standard deviations"（第 272 行）和 "standard deviation 1.0"（第 496 行）。修改：正文中写 "standard deviation"。在标题中，若已定义，"std" 可以接受。
- 🟡 WARN L.9 **LeJEPA**："using LeJEPA's Epps-Pulley SIGReg anti-collapse loss"（第 194 行）。这指的是一篇先前工作，但它在 references.bib 中没有自己的条目。所引用的 balestriero2026prh 是 "Proving and Improving the Platonic Representation Hypothesis with JEPAs"。修改：引用 LeJEPA 论文，或去掉这个名称。
- 🟡 WARN L.9 **Sup-MLP**："outperforms text cosine and the Sup-MLP baseline"（第 174 行）。它在第 246 行定义该基线之前就被使用，而且用的是不同的名称（见 F.1）。
- 🔵 INFO L.9 **kNN / $k$-NN**："Text-kNN-Struct (Cold-Brew style structural imputation"（第 246 行）和 "feature-space $k$-NN imputation"（第 379 行）。两者都很常见，但 "$k$-nearest-neighbor" 从未写出全称。
- 🔵 INFO L.9 **RMSE**："the population root-mean-square error of the aligned score"（第 116 行），后接 $\mathrm{RMSE}_{\mathrm{cold}}$。该术语在符号之前刚好被展开，可以接受。加上 "(RMSE)" 会使联系更明确。
- 🔵 INFO L.9 **GPU**："one NVIDIA L4 GPU"（tab7 标题）。足够常见，可以不管。
- 🔵 INFO L.9 **重复定义**：GCV 被定义了两次（"Generalized Cross-Validation (GCV)"，第 78 行和第 214 行）。PPR（"personalized PageRank (PPR)"，第 78 行；"Personalized PageRank (PPR)"，第 98 行）、ROC-AUC 和 SBM（第 160 行和第 164 行）、以及 MRR（第 87 行、第 244 行，以及 tab2 标题中的 "Mean Reciprocal Rank (MRR)"）也是如此。每个只在正文中定义一次。标题可以重复定义。
- 🟢 PASS L.9：GNNs（第 72 行）、TAGs（第 87 行）、PCA（第 208 行）、SVD（第 218 行）、GW（第 359 行）和 KL（第 500 行）在首次使用时已展开。GCN、GraphSAGE、SEAL、BUDDY、DGI、BGRL、GraphMAE、MaskGAE、H2GCN 和 Cold-Brew 在首次使用时有引用。

### F.1 一致性

#### 方法、编码器和基线名称

- 🟡 WARN F.1 **"degree gate" 与 "degree-adaptive fusion"**：标题写 "Degree-Adaptive Fusion"，摘要写 "this degree gate"，引言写 "a degree-adaptive fusion rule"（第 74 行）。下一段随即在 "gate" 一词被引入之前就写 "A structural score for the gate"（第 76 行）。第 3.1 节（"How Much to Trust Structure: Degree-Adaptive Fusion"）从未说 "gate"，而第 4.3 节题为 "The Gate across Structural Scores"。其他变体："Degree-adaptive weighting helps the tower"（第 272 行）、"the degree-fused tower"（第 304 行）、"so we keep the global rule"（第 322 行）、"the mixing rule"（第 169 行）。修改：在第 74 行和第 3.1 节，说一次 "degree-adaptive fusion, which we call the degree gate"，然后通篇使用 "the gate"。
- 🟡 WARN F.1 **SIGReg-JEPA 与 SIGReg**：正文写 "SIGReg-JEPA"（40 次）。表格使用 "SIGReg"：tab1 表头 "SIGReg (structure) & SIGReg"，tab12 和 tab14 表头 "& SIGReg & Spectral"，tab15 各行 "SIGReg + gate"。"SIGReg" 也是损失的名称（"SIGReg weight"、"the same SIGReg loss"），所以简称有歧义。引言把该编码器称为 "a negative-free JEPA trained on personalized PageRank (PPR) node pairs"（第 78 行）。图 1 标题称之为 "a good-view JEPA over distinct PPR node pairs"。相关工作称之为 "Our PPR-pair encoder"（第 382 行），第 272 行写 "the JEPA structural encoder"。修改：在引言中称其为 "SIGReg-JEPA"，并在每个表头中使用该名称（或一次性定义一个简称）。
- 🟡 WARN F.1 **Spectral-PPR 与 Spectral**：tab12、tab14 和 tab15 写 "Spectral"（"Spectral + gate"、"& SIGReg & Spectral \\"）。正文写 "Spectral-PPR"（43 次），摘要写 "its training-free spectral variant"。tab15 标题承认了这种简写（"SIGReg and Spectral are \method's two structural encoders"）。修改：使用全称，或在每个使用简称的表中定义简称。
- 🟡 WARN F.1 **"Platonic Graph Alignment" 与 "Graph Platonic Alignment"**：方法是 "Platonic Graph Alignment (\method)"（第 78 行），而定理 1 是 "[Graph Platonic Alignment and Kernel-Mismatch Bound]"（第 104 行），其证明标题是 "(Graph Platonic Alignment)"（第 417 行）。词序颠倒了。如果定理的名称意在与方法区分，请选择明显不同的名称。否则使用同一词序。另见 L.9 中关于 PGJ 字母的说明。
- 🔵 INFO F.1 **"PGJ" 指代什么**：摘要把 PGJ 附在映射上（"one closed-form orthogonal map (PGJ)"），引言把它用于整个无标签得分，tab5 把它用于对齐器（"GCV-Ridge-Polar (PGJ)"）。请只用于一件事。
- 🟡 WARN F.1 **Sup-MLP-Link 与 Sup-MLP**："Sup-MLP-Link" 在正文中出现 6 次。"Sup-MLP" 出现在 "the Sup-MLP baseline"（第 174 行）、tab1 标题 "Sup-MLP and BadView-SSL come from an earlier run" 以及 tab1 表头 "& Sup-MLP &" 中。引言称之为 "a supervised MLP"（第 87 行）。修改：使用同一个名称。
- 🟡 WARN F.1 **BadView-SSL 与 bad-view SSL**：当正文指的是该基线时，在 "BadView-SSL" 和其他形式之间切换："a supervised MLP and bad-view SSL on every row"（第 87 行）、"the original bad-view baseline"（第 91 行）、"anonymous-GCN bad-view SSL"（第 396 行）、"Bad-view node-corruption SSL (triangles)"（图 3 标题）以及 "same-node augmentation SSL (BadView-SSL)"（tab1 标题）。修改：基线写 "BadView-SSL"，理论中泛指这一类时保留 "bad-view SSL"。
- 🔵 INFO F.1 **双塔命名**：形式有 "two-tower model"、"two-tower text model"、"the tower"、"text tower"、"supervised tower"、"the fused tower"，以及把 "two-tower" 当名词使用（"than the tuned two-tower on the three larger graphs"，第 87 行；"the two-tower's selected setting"，第 304 行）。连字符的使用到处一致（🟢）。可选：每一节首次提到时用 "two-tower model"，之后用 "the tower"。
- 🔵 INFO F.1 **双层编码器名称**："neural bilevel SIGReg + $P^\star(Z)$ JEPA"（图 2 标题）、"symmetric bilevel SIGReg + $P^\star(Z)$"（第 228 行）、"symmetric neural bilevel"（第 366 行）和 "bilevel $P^\star$"（tab2 标题）。

#### 大小写

- 🟡 WARN F.1："symmetric Bilevel SIGReg + $P^\star(Z)$"（第 490 行）对比 "symmetric bilevel SIGReg + $P^\star(Z)$"（第 228 行）。修改：把 "bilevel" 改为小写。
- 🟡 WARN F.1："geometric-length Personalized PageRank (PPR) random walks"（第 98 行）对比 "personalized PageRank (PPR) node pairs"（第 78 行）和 "personalized PageRank propagation"（第 382 行）。修改：改为小写，并去掉第二次定义。
- 🟡 WARN F.1："five homogeneous Text-Attributed Graphs from \citet{wang2025generalization}"（第 242 行，句中，没有缩写）对比 "five text-attributed graphs"（摘要、第 244 行、第 253 行、第 330 行、第 392 行）。大写只有在定义处 "Text-Attributed Graphs (TAGs)"（第 87 行）才说得通。修改：第 242 行改为小写，或写 "TAGs"。
- 🟡 WARN F.1："Cold-start New-to-Existing Mean Reciprocal Rank"（tab2 标题）、"zero-shot to New-to-New links"（第 374 行）和 "on New-to-New links of the target graph"（tab3 标题），对比 "new-to-existing links"（第 220 行、第 244 行、第 379 行、tab1 标题）和 "new-to-new links"（第 220 行）。修改：处处使用小写。
- 🔵 INFO F.1："on Source Graph A and applies it zero-shot ... on a disjoint Target Graph B"（第 374 行）对比 "the target graph"（tab3 标题）。小写就够了。
- 🟡 WARN F.1：标题大小写混用。"Capacity Versus View Control"（第 338 行）把介词大写，而 "The Gate across Structural Scores"（第 265 行）和 "Choosing a Text Encoder without Labels"（第 324 行）把介词小写。修改："Capacity versus View Control"。

#### 词语和符号变体

- 🟡 WARN F.1："vs." 出现 2 次，在 "Good-View vs.\ Bad-View Nuisance"（定理 2 标题，第 112 行）和 "(0.181 vs.\ 0.241)"（tab5 标题）中。"versus" 出现 37 次。修改：两处都使用 "versus"。
- 🟡 WARN F.1：比值混用 "$\times$" 和 "times"。一组写 "by 2.9 to 13.1$\times$"（第 342 行）、"by 1.2$\times$ on Cora"（第 344、396 行）和 "up to 4$\times$ higher Hits@10"（第 359 行）。另一组写 "4 to 20 times faster"（摘要，第 87 行）、"about 20 times less training time"（第 304 行）和 "1.4 to 6.1 times as long"（第 306 行）。修改：选择一种形式。
- 🟡 WARN F.1："Cora AUC & ... & WikiCS AUC"（tab4 表头）对比其他各处的 "ROC-AUC"。修改：表头中写 "ROC-AUC"。
- 🔵 INFO F.1："std"（标题，第 346 行）对比 "standard deviation"（第 272 行、第 496 行）。见 L.9。
- 🔵 INFO F.1："on arXiv"（摘要）、"the chronological arXiv split"（第 306 行）和 "arXiv uses the chronological split"（tab7 标题），对比 "ogbn-arxiv"（7 次）。如果 "arXiv" 意在作简称，这没问题，但请说明一次。
- 🔵 INFO F.1："the mean nonzero squared singular value"（第 493 行）是唯一不带连字符的 "non-" 词。其他各处都带连字符（"non-isolated"、"non-trivial"、"non-negative"、"non-neighbor"）。修改："non-zero"。
- 🔵 INFO F.1：定理和证明的标题不一致。定理 2 是 "Cold-Start Link Error and Good-View vs.\ Bad-View Nuisance"，但其证明是 "(Cold-Start Link Error and Nuisance Leakage)"。定理 3 是 "Learned Linear Predictor Recovers the Signed Spectrum"，但其证明是 "(Learned Linear Predictor $P_S$)"。定理 2 用 "(a)/(b)" 标记各部分，而定理 3 用 "1/2/3"（证明："Part (a)." 对 "Part 1."）。证明与其定理相对应，所以这只是小问题。
- 🔵 INFO F.1：MRR 被定义了三次，标点各不相同："(0.006 to 0.057 Mean Reciprocal Rank, MRR)"（第 87 行）、"Mean Reciprocal Rank (MRR)"（第 244 行）和 tab2 标题。只定义一次，并使用括号。

#### 破折号类型

- 🟡 WARN F.1："plus the Kullback--Leibler (KL) term"（第 500 行）使用了 en dash。所有其他双人名术语都用连字符："Davis-Kahan bound"（图 2 标题）、"Epps-Pulley"、"Entropic Gromov-Wasserstein"、"Eckart-Young theorem"（第 458 行）和 "Sinkhorn-Procrustes"。修改："Kullback-Leibler"。这也消除了 F.2 下计数的两个破折号之一。
- 🟢 PASS F.1：任何地方都没有 em dash（---、—）或 Unicode en dash。正文中的数值范围一致地使用 "to"。"--" 范围和空单元格标记只出现在表格内。

#### 数字格式

- 🔵 INFO F.1：源文件中千位分隔符有两种写法："Cora (2,708 nodes, 5,278 undirected edges)"（第 242 行）、"(22,662 nodes"（第 394 行）和 "up to 5,000 random non-isolated pairs"（第 493 行），对比 "at most 3{,}000 new-to-existing test edges"（第 244 行）、"369{,}033 observed edges" 和 "1{,}684\,s"（第 306 行）、以及 "up to 10{,}000 epochs"（第 502 行）。在文本模式下两者打印结果相同，所以 PDF 不受影响。不过还是把源文件统一一下。
- 🔵 INFO F.1：节点数有两种风格。Amazon-ratings 是 "On 24.5k-node Amazon-ratings"（第 368 行）和 "(24,492 nodes, 0.380)"（第 242 行）。BookHis 是 "on 41.6k-node BookHis"（第 490 行）和 "BookHis (41,551 nodes"（第 242 行）。可选：使用同一种风格。
- 🔵 INFO F.1：四位数的技术常数没有逗号（"4096-dimensional"、"$d = 1703$"、"batch size 2048"），而计数有逗号（"5,000"、"3{,}000"、"1{,}000"）。对于维度和批大小，这可以接受。

#### 已检查且一致

- 🟢 PASS F.1 "e.g." 风格：有 0 个 "e.g." 和 0 个 "i.e."；论文通篇写 "for example"。
- 🟢 PASS F.1 "two-tower"：始终带连字符（21 个 "two-tower" 加上行首和表头的 7 个 "Two-tower"）。没有 "two tower"。
- 🟢 PASS F.1 "cold-start"：作形容词时带连字符（"cold-start link prediction"），作名词时分开写（"what makes structure useful in cold start"，第 74 行；"Chronological cold start on ogbn-arxiv"，tab15 标题）。这是一致的规则，所以我否决脚本的 WARN。"closed-form"/"in closed form"、"bad-view SSL"/"under the bad view"、"message-passing encoder"/"without message passing" 同样如此：脚本的四个 F.1 WARN 都是正确的形容词/名词对。
- 🟢 PASS F.1：这些名称在各处拼写相同："Mutual-10NN"、"Hits@10"、"OpenAI emb-3"、"Platonic-Wiki-BERT"、"GCV-Ridge-Polar"、"Epps-Pulley"、"Amazon-ratings"、"Roman-empire"、"WikiCS"、"CiteSeer"、"PubMed" 和 "BookHis"。标签 "Section~"、"Table~"、"Figure~"、"Appendix~" 和 "Theorem~" 始终写全，没有缩写形式。

### F.2 破折号不超过几个

- 🟢 PASS F.2：正文和标题中恰有 2 个破折号。一个是 "Numerical verification of Theorems~\ref{thm:align}--\ref{thm:heterophily}"（图 2 标题，正确的范围破折号）。另一个是 "the Kullback--Leibler (KL) term"（第 500 行）。任何地方都没有 em dash（"---" 或 "—"）。我确认脚本的计数。
- 🔵 INFO F.2："Kullback--Leibler" 可改为 "Kullback-Leibler"（见 F.1）。这样只剩一个破折号，而 "Theorems 1 to 3" 也能把它去掉。表格内的 "--" 标记（空单元格、"2--3"、"5{,}675--7{,}600"）留给表格审阅者处理。

### F.3 仅在必要处使用粗体（正文）

- 🟢 PASS F.3：`main.tex` 在表格之外有 14 处 `\textbf`，全部是结构性标签，不是强调：
  - 定理 2 的部分标签 "\item[\textbf{(a)}]" 和 "\item[\textbf{(b)}]"。
  - 定理 3 的条目标题 "\textbf{Identity-predictor collapse:}"、"\textbf{Signed recovery via $P_S$:}" 和 "\textbf{Rotational equivariance:}"。
  - 算法的步骤标签 "\textbf{Stage 1 (topology-only encoder):}"、"Stage 2"、"Stage 3" 和 "\textbf{Cold-start inference ($v \in V_{\mathrm{test}}$):}"。
  - 证明的部分标签 "\textbf{Part (a).}"、"Part (b)."、"Part 1."、"Part 2." 和 "Part 3."。

  正文中没有任何句子或短语为强调而加粗，唯一的 `\emph` 用法是两个被定义的术语 "\emph{good views}" 和 "\emph{bad views}"（第 76 行）。我把脚本的 WARN 降为 PASS。
- 🔵 INFO F.3：定理 2 使用粗体字母 "(a)/(b)"，而定理 3 使用普通的 enumerate 编号加粗体标题。可选：使两种风格一致。

### 计数

- 🔴 FAIL：2（MLP 和 SSL 从未展开）
- 🟡 WARN：29（L.7：6，L.9：8，F.1：15）
- 🔵 INFO：约 25
- 🟢 PASS：14（包括 L.9 下被否决的 6 个脚本候选项）


## B09 — 格式与引用密度 (F.4, F.5, F.6, F.7, C.4)

检查依据源文件：`paper/main.tex`（全部 513 行）、全部 15 个 `paper/tables/*.tex`（每个标题、表头单元格和行标签）、`paper/references.bib`（51 条）。没有 PDF，因此图内标签（`figs/*.pdf` 内的文字）未检查。

第 2 阶段交叉核对：F.4 的"冒号后大写"命中项（`from \citet{wang2025generalization}: Cora`）是误报（专有名词）。F.6 命中项 `0.0005` 是损失权重，不是结果（误报）。F.4 的表头计数在下文重新解读。F.7 的计数在实质上正确，具体案例列于下文。

---

### F.4 仅在需要时大写

#### 正文

- 🟡 警告 F.4 — 缩写的普通名词全称大小写不一致。大写的有：`Text-Attributed Graphs (TAGs)`（第 87 行，第 242 行 `homogeneous Text-Attributed Graphs`）、`Mean Reciprocal Rank, MRR`（第 87 行）、`Mean Reciprocal Rank (MRR)`（第 244 行）、`Generalized Cross-Validation (GCV)`（第 78、214 行）、`Personalized PageRank (PPR)`（第 98 行）、`Hard Principal Component Analysis (PCA)`（第 208 行）、`polar Singular Value Decomposition (SVD)`（第 218 行）、`Graph Convolutional Network`（第 246 行）。小写的有：`graph neural networks (GNNs)`（第 72 行）、`personalized PageRank (PPR)`（第 78、382 行）、`stochastic block model (SBM)`（第 160、164 行）、`receiver operating characteristic area under the curve`（第 160、164 行）、`mean squared error (MSE)`（第 198 行）、`multilayer perceptron`（第 246 行）。修改：全部改为小写（`text-attributed graphs`、`mean reciprocal rank`、`generalized cross-validation`、`personalized PageRank`、`principal component analysis`、`singular value decomposition`、`graph convolutional network`）。仅在 PageRank 和人名上保留大写。
- 🟡 警告 F.4 — `Personalized PageRank (PPR)`（第 98 行）与 `personalized PageRank (PPR)`（第 78 行）：同一术语有两种写法，且被定义了两次。修改：改为小写，并只定义一次（第 78 行）。
- 🟡 警告 F.4 — `Entropic Gromov-Wasserstein`（第 353 行图注、第 359 行、第 496 行）："entropic"是形容词，不是名称的一部分。修改：`entropic Gromov-Wasserstein`。
- 🟡 警告 F.4 — `fits one orthogonal map $Q_{\mathrm{src}}$ on Source Graph A and applies it zero-shot to New-to-New links on a disjoint Target Graph B`（第 374 行）。修改：`source graph A`、`new-to-new links`、`target graph B`。论文其他地方写作 `new-to-new links`（第 220 行）和 `new-to-existing links`（第 220、244 行，tab1 图注）。
- 🟡 警告 F.4 — 表格标题：`Cold-start New-to-Existing Mean Reciprocal Rank (MRR)`（tab2_heterophilic.tex）和 `Zero-shot cross-graph transfer on New-to-New links`（tab3_cross_graph.tex）。修改：`new-to-existing MRR` 和 `new-to-new links`。MRR 已在正文中定义，因此 tab2 的标题可以省去全称。
- 🟡 警告 F.4 — `For symmetric Bilevel SIGReg + $P^\star(Z)$`（第 490 行）与 `symmetric bilevel SIGReg + $P^\star(Z)$`（第 228 行）及 `symmetric neural bilevel`（第 366 行）。修改：第 490 行的 `bilevel` 改为小写。表格行标签 `Bilevel + $P^\star$ (fused)` 位于单元格开头，无需修改。
- 🟡 警告 F.4 — 章节标题 `\subsection{Capacity Versus View Control}` 将介词大写，而其他标题的介词为小写：`The Gate across Structural Scores`、`Choosing a Text Encoder without Labels`，以及定理标题 `Good-View vs.\ Bad-View Nuisance`。修改：`Capacity versus View Control`。
- 🟡 警告 F.4 — 粗体行首标签后的冒号之后出现大写：`\textbf{Identity-predictor collapse:} Solving`、`\textbf{Signed recovery via $P_S$:} The predictor-equipped objective`、`\textbf{Rotational equivariance:} Under`（定理 3，第 139–153 行）。算法部分也是如此：`\textbf{Stage 1 (topology-only encoder):} Compute`、`\textbf{Stage 2 (GCV-Ridge-Polar map):} Compute`、`\textbf{Stage 3 (calibration):} Estimate`、`\textbf{Cold-start inference ($v \in V_{\mathrm{test}}$):} Compute`（第 228–231 行）。修改：每个标签以句号结尾（`Identity-predictor collapse.`），与 `\paragraph` 标题和 `\textbf{Part (a).}` 一致，这样后面的大写就是句首大写。否则将下一个单词改为小写。
- 🔵 信息 F.4 — 四个图注中的面板或列表标签 `(a)`、`(b)`、`(c)` 之后出现大写（例如 `(a) A topology-only structural encoder`、`(b) The weight as a function of degree`、`(a) Zero violations`、`(a) Cold-start MRR`、`(a) On WikiCS`），定理 2 中也是（`\textbf{(a)} Under`、`\textbf{(b)} Consider`）。每个标签后都是完整句子的开头，且用法一致。严格解读的话，指南要求列表标签之后用小写。可选修改。
- 🟢 通过 F.4 — 正文中每个 `: ` 之后的大写都是专有名词或标题：`: Cora (2,708 nodes`、`: Wisconsin (homophily 0.196)`、`: RoBERTa \citep`、`Topology: Degree-Adaptive`、`Structure: Degree-Adaptive`、`Helps: Degree Breakdown`。其他地方遵守了冒号后小写的规则（例如 `Left: MRR when`、`Right: gate minus`、`$^{*}$: the 95\%`、`Candidates: 500 random`）。论文中没有破折号。
- 🟢 通过 F.4 — 命名概念和方法正确地保留了大写：Platonic Representation Hypothesis、Joint-Embedding Predictive Architectures、Epps-Pulley、Davis-Kahan、Ky Fan、Eckart-Young、Kullback--Leibler、Stiefel、Procrustes，以及方法和基线名称（Sup-MLP-Link、BadView-SSL、EmbGCN、GoodView）。

#### 表头与行标签（逐个单元格检查）

- 🔵 信息 F.4 — 全部 15 个表格的表头和行标签单元格都使用句首大写形式：首词大写，其余小写。示例：`Dataset`、`Structure`、`Text encoder`、`Text cosine`、`Fixed $w$`、`Gate`、`Degree only`、`Full-ranking MRR`、`Per-degree logistic`、`Exact-degree` / `coverage`、`Modes, link score`、`Architecture and view`、`Alignment method (structure only)`、`Fused (fixed $w$)`、`Dataset (hom.)`、`Score`、`Popularity`、`Method`、`Random`、`Matched`、`Exact`、`Full`、`Alone`、`Raw`、`Centered`、`Nodes / observed edges`、`Params, SIGReg-JEPA`、`Two-tower (best setting)`。第 2 阶段的脚本把这些首词大写算作违规。本次审查将指南理解为禁止表头内使用 Title Case，而这些单元格均未使用，因此不是不通过。如果作者按字面理解指南（表头中完全不允许大写），则所有这些单元格都需要改为小写，并在所有表格中保持一致。
- 🟡 警告 F.4 — 表头单元格中间出现大写：`Source to Target`（tab3_cross_graph.tex）。修改：`Source to target`，与行标签 `Cora to CiteSeer` 一致。
- 🟡 警告 F.4 — 有一个行标签为小写，而其他所有行标签都是大写：`\textit{share of edges}`（tab8_degree_breakdown.tex，四行），其旁边是 `Text`、`Structure`、`Fused`。修改：`\textit{Share of edges}`，或将该表所有行标签改为小写。
- 🟢 通过 F.4 — 以运算符开头的子列标签一致地使用小写：`+ prior`、`+ fixed $w$`、`+ gate`、`+ gate$_{\text{wide}}$`、`Gate $-$ fixed $w$`、`Gate $-$ (full ranking)`。

---

### F.5 段落标题

已检查全部 19 个 `\paragraph{}` 标题：`Regularized Spectral-PPR oracle.`、`Uniform-marginal neural SIGReg-JEPA.`、`Symmetric bilevel predictor for heterophily.`、`Is the degree gate needed?`、`Where the gate's gain comes from.`、`Comparison with DEAL.`、`Comparison with LEAP.`、`Chronological arrival on ogbn-arxiv.`、`Training cost.`、`Inductive cold-start link prediction.`、`Structural embeddings and text-attributed graphs.`、`Graph self-supervised learning.`、`JEPAs and Platonic alignment.`、`Limitations.`、`Splits and text encoders.`、`Structural JEPA training.`、`GCV-Ridge-Polar alignment and fusion calibration.`、`View controls and unpaired alignment.`、`LEAP port.`

- 🟢 通过 F.5 — 全部 19 个标题使用句首大写：仅首词大写，外加专有名词和缩写（SIGReg-JEPA、DEAL、LEAP、JEPAs、Platonic、GCV-Ridge-Polar）。除 `Is the degree gate needed?`（问号合适）外，均以句号结尾。全部使用同一个 `\paragraph` 命令。
- 🟢 通过 F.5 — 证明中的粗体行首标签彼此一致，也与各自的定理一致：`\textbf{Part (a).}` 和 `\textbf{Part (b).}` 对应定理 2 的 (a)/(b)；`\textbf{Part 1.}`、`\textbf{Part 2.}` 和 `\textbf{Part 3.}` 对应定理 3 的编号项。
- 🟡 警告 F.5 — 定理 3 的条目标签使用了与论文其余部分不同的风格：用冒号而不是句号（`\textbf{Identity-predictor collapse:}`、`\textbf{Signed recovery via $P_S$:}`、`\textbf{Rotational equivariance:}`）。算法中的 `\textbf{Stage 1 (topology-only encoder):}` 等标签也是如此。修改：使用句号，如 F.4 下所述。这些标签已经是句首大写形式。
- 🔵 信息 F.5 — `\paragraph` 使用 ICML 默认样式。如果会议样式允许，指南建议使用 `\renewcommand{\paragraph}[1]{\vspace{1.25mm}\noindent\textbf{#1}}`（与第 2 阶段相同）。
- 🔵 信息 F.5 — 一些小节混用了无标题段落和有标题段落。§"The Gate across Structural Scores" 以两个无标题段落开头，之后才是有标题段落。"Conclusion and Discussion" 有两个无标题段落，然后是 `Limitations.`，再是一个无标题段落。这是可以接受的，但可以考虑给开头的段落加标题（例如 `Two-tower baseline.`），或将 `Limitations.` 移到末尾。

---

### F.6 结果精度

- 🟢 通过 F.6 — MRR、Hits@10、ROC-AUC 和相关系数在正文和表格中全程使用三位小数。边的百分比、保留率和覆盖率为整数，下文所述情况除外。数值 `0.0005`（第 500 行）是损失权重，不是结果。
- 🟡 警告 F.6 — 同一个保留率数字有两种精度：`one orthogonal map transfers zero-shot across disjoint graphs with up to 98.7\% retention`（第 91 行），而表 3 对该图对报告的是 `99\%`，第 374 行写的是 `keeps 76\% to 99\% of the MRR`。修改：第 91 行改为 `up to 99\%`。
- 🟡 警告 F.6 — 相对增益给出的精度高于其三位小数输入所能支持的精度：
  - `raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)`（第 368 行）。输入 0.167 和 0.241 允许的范围是 43.6% 到 45.0%。修改：`44\%`。另见下文的数值不一致。
  - `(0.261 to 0.402 on LLM2Vec, 54.0\% relative)`（第 511 行）。输入允许的范围是 53.5% 到 54.5%。修改：`54\%`。
  - `SIGReg-JEPA outperforms anonymous BadView-SSL by 2.9 to 13.1$\times$`（第 342 行）。上端是 0.353/0.027，而两位数的分母允许的范围是 12.8 到 13.3。修改：`about 3 to 13$\times$`。
- 🟡 警告 F.6 — 正文中引用的许多 MRR 差值与表中四舍五入后条目的差值相差 0.001。它们很可能是在四舍五入之前计算的，但对照表格检查的读者会看到不一致：
  - `Fused SIGReg-JEPA stays ahead on Cora and CiteSeer by 0.005 to 0.014 MRR`（第 272 行）。表 6 给出的最大值是 Cora 0.397 − 0.384 = 0.013。同样的 `0.014` 还出现在图 4 图注（`comes within 0.014 MRR`）、表 6 图注、相关工作（`it comes within 0.014 MRR`）和局限性（`comes within 0.014 MRR of fused SIGReg-JEPA`）中。
  - `on CiteSeer with SIGReg-JEPA (by 0.013 to 0.031 MRR`（第 286 行）：表 12 给出 0.483 − 0.471 = 0.012。
  - `loses on the two densest graphs, WikiCS and BookHis (by 0.016 to 0.046)`（第 286 行）：表 12 给出 0.495 − 0.450 = 0.045。
  - `ties in 4 and loses in 4, by 0.015 to 0.047`（第 292 行）：表 14 给出 BookHis matched 0.462 − 0.476 = −0.014。
  - `$+0.058$ random`（第 296 行）：表 15 给出 0.658 − 0.601 = 0.057。
  - `Raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs (by 0.049 to 0.107 MRR)`（第 374 行）：表 3 给出 0.470 − 0.364 = 0.106。同一段中，`(by 0.031 to 0.053` 对应 0.470 − 0.440 = 0.030，`below them by 0.038 from WikiCS to Cora` 对应 0.298 − 0.337 = −0.039。
  - `by 0.006 to 0.057 MRR`（第 87、276 行）：由表 10 算出的最小值是 0.007（例如 0.518 − 0.511）。表 13 显示 +0.006，因此这一处有表 13 支持。

  修改：引用由四舍五入后的表值计算出的差值，或者说明一次（例如在附录 B 中）差值是在四舍五入之前计算的。
- 🟡 警告 F.6 — 正文中的一个数值与表格不符：`(0.167 to 0.241)`（第 368 行）与表 5 的 `Unwhitened Stiefel & 0.240 & 0.184 & 0.242 & 0.169` 不一致。如果基线相同，正文应为 0.169，相对增益约为 43%，而不是 44.3%。请核实第 368 行的 "unwhitened Procrustes" 与表 5 的 "Unwhitened Stiefel" 是否为不同的运行。
- 🟡 警告 F.6 — 正文中的一个数值与表格不符：`(for example, 0.139 to 0.225 MRR for WikiCS edges with $d_u$ from 8 to 15)`（第 322 行），而第 316 行写的是 `0.133 versus 0.245`，表 8 对该分桶显示 `0.133`。修改：使用 0.133，或说明这是单独的一次运行。
- 🟡 警告 F.6 — 在声称使用相同划分和候选集的各表之间，同一个条目不一致：CiteSeer SBERT 随机负样本下的融合 Spectral-PPR 在表 12 中是 `0.478`（`CiteSeer & 0.438 & 0.471 & 0.458 & \textbf{0.504} & 0.483 & 0.478`），在表 14 中是 `0.482`，在表 1、6 和 10 中是 `0.483`。使用匹配负样本时，表 12 中是 `0.665`，表 10 和 14 中是 `0.667`。修改：统一这些数值，或注明运行不同。这也影响 `Spectral-PPR ties it on CiteSeer`（第 286 行）。
- 🟡 警告 F.6 — 表 7（tab7_cost.tex）对数百和数千秒的计时给出了一位小数，且标准差很大：`1684.0 $\pm$ 441.7`、`986.9 $\pm$ 19.7`、`494.4 $\pm$ 77.5`、`125.4 $\pm$ 37.8`。修改：对 100 秒及以上的数值使用整数（例如 `1{,}684 $\pm$ 442`），正文已经这样做了（`125\,s`、`1{,}684\,s`）。
- 🟡 警告 F.6 — 相邻句子中差值的精度混用：`(by 0.10 to 0.33 MRR, 95\% query bootstrap intervals)` 和 `(by 0.04 to 0.28)`（第 290 行）使用两位小数，而下一个分句 `(by 0.011 to 0.086)` 以及论文其余部分使用三位。`by up to 0.11 MRR on WikiCS`（第 316 行）和 `by up to 0.004` 也类似。修改：MRR 差值全程使用三位小数，或有意地只对粗略范围保留两位小数。
- 🔵 信息 F.6 — 正文中的训练时间在约 15 秒以下保留一位小数（`13.0\,s`、`6.1\,s`、`8.4\,s and 12.0\,s`），在其以上为整数（`26\,s and 91\,s`、`125\,s`、`297\,s`）。在同一句中读起来是混用的：`On PubMed and BookHis the tower takes 34\,s and 129\,s, against 8.4\,s and 12.0\,s for Spectral-PPR and 26\,s and 91\,s for SIGReg-JEPA`。作为两位有效数字可以接受，但 `12\,s` 和 `13\,s` 会更统一。
- 🔵 信息 F.6 — `trains 4 to 20 times faster`（摘要，第 87 行）。对于 WikiCS，125.4 / 6.1 = 20.6，四舍五入为 21。作为近似范围没有问题，第 304 行的 "about 20 times" 与之一致。
- 🔵 信息 F.6 — 在表 8 中，WikiCS 的占比行混用了 `0.3\%`、`0.8\%` 与 `2\%`、`4\%`、`7\%`、`86\%`。可以接受，因为小数只用于 1% 以下的数值。
- 🔵 信息 F.6 — 同质性在正文（第 242 行）中写作 `homophily 0.196`、`Cornell (0.131)`、`Texas (0.108)`、`Amazon-ratings (24,492 nodes, 0.380)`，而在表 2 中写作 `Wisconsin (0.20)`、`Amazon (0.38)`。这是表格和正文使用不同精度，可以接受。
- 🔵 信息 F.6 — 参数量混用了有效数字位数：表 7 中 `11.64M` 和 `1.77M` 旁边是 `243K`，而正文使用 `11.6M`。考虑在表中使用 `11.6M`。
- 🔵 信息 F.6 — τ0 网格 `\{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}`（第 493 行）只给部分数值加了尾随零。这是超参数列表，所以只是外观问题：`\{0.1, 0.5, 1.5, 3, 8, 20\}`。
- 🔵 信息 F.6（超出本规则范围，已转交数值审查者）— `reproduces the full SIGReg-JEPA trainer (0.254 versus 0.255 MRR on Cora, 0.291 versus 0.299 on WikiCS)`（第 342 行）。表 1、6 和 8 给出完整训练器在 Cora 和 WikiCS 上 SBERT 仅结构 MRR 为 0.284–0.287 和 0.428–0.432。请说明 0.255 和 0.299 来自哪种配置。

---

### F.7 数字是否使用数学模式

- 🟢 通过 F.7 — 表格：每个数值单元格都是纯文本。在表 13 中，符号写作纯文本 `+0.040` 和数学模式负号 `$-$0.003`，在该表内部是一致的。图注使用纯文本数字。
- 🟢 通过 F.7 — 正文：结果几乎全部是纯文本（据第 2 阶段，约 230 个纯文本小数）。带符号的差值一致地使用数学模式（`$-0.004$ to $+0.007$`、`$+0.058$ random`、`$-0.013$ to $+0.012$`、`$-0.019$ to $+0.014$`、`$+0.078$ to $+0.141$`），因负号的缘故这是合理的。方程内部的数值（`$r = 0.926$`、`$k = 128$`、`$\alpha = 0.85$`、`$\rho = 1.0$`、`$\beta = \lambda_k = 0.135$`）本身就属于数学内容。
- 🟡 警告 F.7 — 无符号的单独结果使用了数学模式，而正文中所有其他结果都是纯文本：`CiteSeer ($0.991$), and WikiCS ($0.819$)` 和 `BookHis ($0.065$)`（第 334 行）。修改：`CiteSeer (0.991), and WikiCS (0.819)` 和 `BookHis (0.065)`。`$r = 0.985$` 作为方程保留，或一律写作 `r = 0.985`。`PubMed ($-0.175$)` 因负号可以保留数学模式。
- 🟡 警告 F.7 — 同一个超参数有两种写法：`with SIGReg weight $0.05$ and half-domain`（第 490 行）与 `SIGReg weight 0.05 with 128 slices`（第 496 行）及 `SIGReg weight (0.05)`（tab4 图注）。修改：第 490 行改为 `SIGReg weight 0.05`。
- 🔵 信息 F.7 — `(eigenvalue $1$ on $\sqrt{\pi_\nu}$` 和 `and $0$ on every nuisance-bearing direction`（第 454 行，证明中）。在证明中、与符号相邻时使用数学模式是可以接受的。可选修改。
- 🔵 信息 F.7 — 数学模式内的间距不一致：图注（tab1、tab2、tab3）中是 `$k=128$`、`$k=256$`、`$k=64$`，而正文中是 `$k = 128$`。仅为外观问题。

---

### C.4 引用密度

各节的引用命令数（我的计数与第 2 阶段一致）：引言 13（约每千词 12 个）、理论分析 1（约每千词 1 个）、方法 4、实证研究 17（在 4.6k 词中约每千词 4 个）、相关工作 30（约每千词 48 个）、结论 0、附录 A 1、B 2、C 0。相关工作中大量引用是正常的。下面的失衡和缺口才是真正的问题。

- 🟡 警告 C.4 — 重复的引用列表。`GCN \citep{kipf2017gcn}, GraphSAGE \citep{hamilton2017graphsage}, SEAL \citep{zhang2018seal}, and BUDDY \citep{chamberlain2023buddy}` 在引言（第 72 行）和相关工作（第 379 行）中一字不差地出现。`DGI \citep{velickovic2019dgi}, BGRL \citep{thakoor2022bgrl}, GraphMAE \citep{hou2022graphmae}, and MaskGAE \citep{li2023maskgae}` 同样出现在第 76 行和第 385 行。这使引言在两处引用过重。修改：在相关工作中保留完整列表，在引言中只引用一两个代表，或者反过来。
- 🟡 警告 C.4 — "Theoretical Analysis" 在约 840 词中只有一处引用（`\citep{schonemann1966procrustes,davis1970rotation}`）。潜在位置 graphon 模型（`Let a finite latent world consist of $M$ relational states`）没有对 graphon 或潜在位置模型的引用。Davis-Kahan sin Θ 结果有引用，但 `stochastic block model (SBM)`（第 160、164 行）和 `Personalized PageRank (PPR) random walks`（第 98 行）没有。修改：添加标准参考文献（例如潜在空间和 graphon 模型、SBM 用 Holland 等人、PPR 用 Page 等人或已包含的 `gasteiger2019appnp`）。
- 🟡 警告 C.4 — `Mutual-10NN alignment`（首次使用在第 91 行，之后在第 263 行、图 1 图注、第 334 行和第 336 行）从未被引用。互 k 近邻对齐指标来自 Platonic Representation Hypothesis 论文。修改：在首次使用处添加 `\citep{huh2024platonic}`。
- 🟡 警告 C.4 — WebKB：`Wisconsin (homophily 0.196), Cornell (0.131), Texas (0.108), and Amazon-ratings ... plus Roman-empire ... \citep{platonov2023critical}`（第 242 行）。唯一的引用是 Platonov 等人，他们提出的是 Amazon-ratings 和 Roman-empire，而不是 WebKB 图。修改：为 Wisconsin、Cornell 和 Texas 引用通常的 WebKB 来源（Pei 等人，Geom-GCN，2020）。bib 中没有这个条目。
- 🟡 警告 C.4 — `LeJEPA's Epps-Pulley SIGReg anti-collapse loss \citep{epps1983normality,balestriero2026prh}`（第 194 行）提到了 LeJEPA，但 bib 中没有 LeJEPA 论文。所引用的 `balestriero2026prh` 是 "Proving and Improving the Platonic Representation Hypothesis with JEPAs"。相关工作（第 388 行）把引入 SIGReg 的功劳归于该论文。修改：在引入 SIGReg 之处引用 LeJEPA 论文（Balestriero & LeCun，2025），或去掉 "LeJEPA's"。引用审查者应检查哪个是正确的。
- 🟡 警告 C.4 — 方法、实验和附录 B 中提到的标准方法没有引用（这些都不在 references.bib 中）：
  - `FastText`（第 208 行 `anisotropic FastText averages`，第 368、394 行）：Bojanowski 等人，2017。
  - `InfoNCE`（第 270 行 `loss (InfoNCE, or BCE with 3:1 random negatives)`）：van den Oord 等人，2018。
  - `Sinkhorn-Procrustes` / Sinkhorn（第 359 行 `refining via unpaired Sinkhorn-Procrustes`）：Cuturi，2013（如果使用了 Procrustes-Wasserstein 的来源，也应引用）。
  - `variational graph autoencoder reconstruction loss`（第 500 行）：Kipf & Welling，2016。
  - `Adam with cosine learning-rate decay`（第 490、496 行）：Kingma & Ba，2015（余弦衰减可选引用 Loshchilov & Hutter）。
  - `$k$-means++ landmarks`（第 496 行）：Arthur & Vassilvitskii，2007。
  - `Ky Fan variational principle`（第 429、471 行）和 `By the Eckart-Young theorem`（第 458 行）：经典结果。引用是可选的，但在证明中是惯例。
- 🔵 信息 C.4 — 其他未引用的命名项的可选引用：`PageRank`（第 288、500 行）、`batch normalization`（第 500 行）、`PyTorch Geometric`（第 500 行）、`OpenAI emb-3 (text-embedding-3-large)`（第 246 行，可加带 URL 的脚注），以及原始的 Cora、CiteSeer 和 PubMed 来源（目前仅通过 `wang2025generalization` 引用）。
- 🔵 信息 C.4 — 引言在第 87 行引用了 LEAP，但没有在那里引用 `ogbn-arxiv`（它在后面第 296 行用 `hu2020ogb` 引用）。可选：在首次提及处引用。
- 🟢 通过 C.4 — 冷启动基线和最接近的已有工作在首次使用处均已引用：DEAL（第 76 行）、LEAP（第 87 行）、Cold-Brew（第 246 行）、WikiCS（第 242 行）、ogbn-arxiv（第 296 行）、Gromov-Wasserstein（第 359 行）、GCV（第 214 行）、regularized spectral clustering（第 191 行）、Procrustes（第 106、208 行）和 Platonic-Wiki-BERT（第 263 行）。结论和附录 C 没有引用，这对其内容而言是合适的。第 396 行的 BUDDY 之前已被引用。


## B10: 引用 (C.1, C.5, C.6, C.7, C.8)

范围：`paper/main.tex` 和 `paper/tables/*.tex` 中的每个 `\cite*` 命令（24 个源码行；包括表格图注 tab12_deal.tex 和 tab14_leap.tex）以及 `paper/references.bib` 的全部 51 个条目。判断依据为源文件；没有 PDF。参考文献样式为 `icml2026.bst`，其 `format.title` 应用了 `"t" change.case$`，因此标题以句首大写形式打印。这对下面的 C.6 很重要。

计数：🔴 不通过 1 · 🟡 警告 8 · 🟢 通过 7 · 🔵 信息 11

### C.1: 引用相关且是最相关的

- 🔴 不通过 **[C.1]** 搜索："using LeJEPA's Epps-Pulley SIGReg anti-collapse loss \citep{epps1983normality,balestriero2026prh}"（main.tex 第 194 行）。该句提到了 LeJEPA，却引用了 `balestriero2026prh`（"Proving and Improving the Platonic Representation Hypothesis with JEPAs"），这是另一篇论文。SIGReg 是在 LeJEPA 中提出的（Balestriero & LeCun，"LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics"，arXiv:2511.08544，2025），而 LeJEPA 不在 references.bib 中。**修改：** 添加 LeJEPA 条目并在此处引用，例如 `\citep{epps1983normality,balestriero2025lejepa}`。仅当你指的是该论文自身对 SIGReg 的使用时，才保留 `balestriero2026prh`。
- 🟡 警告 **[C.1]** 搜索："proved this for whitened good-view JEPAs, introduced Epps-Pulley SIGReg"（main.tex 第 388 行）。这里把引入 SIGReg 的功劳归于 `balestriero2026prh`，但原始来源是 LeJEPA（见上面的不通过项）。**修改：** "...proved this for whitened good-view JEPAs using the SIGReg loss of LeJEPA \citep{balestriero2025lejepa}..."，或者检查 PRH 论文，仅当它确实提出了 Epps-Pulley 变体时才保留该说法。
- 🟡 警告 **[C.1]** 搜索："Recent theory for Joint-Embedding Predictive Architectures (JEPAs) \citep{lecun2022path,assran2023ijepa,balestriero2026prh} shows that whitened JEPAs"（main.tex 第 76 行）。同一个引用组被用来支持 "recent theory ... shows that whitened JEPAs ... converge"，但 `lecun2022path`（立场论文）和 `assran2023ijepa`（I-JEPA）只是提出了 JEPA，并不包含这样的理论。**修改：** "Joint-Embedding Predictive Architectures (JEPAs) \citep{lecun2022path,assran2023ijepa}. Recent theory \citep{balestriero2026prh} shows that..."（或 `\citet{balestriero2026prh} show that`）。
- 🟡 警告 **[C.1]** 搜索："and knowledge organization \citep{wang2025generalization}"（main.tex 第 72 行）。`wang2025generalization` 讲的是在文本属性图上用 LLM 做推理。它不是链接预测用途（引文发现、推荐、知识组织）的来源。**修改：** 为链接预测的用途引用原始来源或综述，例如 Liben-Nowell & Kleinberg 2007，"The Link-Prediction Problem for Social Networks"，再加上推荐方面的例子，如 bib 中已有的 `ying2018pinsage`。或者去掉该引用。
- 🟡 警告 **[C.1]** 搜索："generate positive views by corrupting the same node or subgraph twice"（main.tex 第 385 行）。第 76 行出现了相同的 "bad views (two corruptions of one observation), as in graph self-supervised methods such as DGI"。这种描述适合 BGRL，但 DGI 是将节点片段与图摘要做对比，只把破坏用于负样本，而 GraphMAE 重建的是单个被掩码的输入，而不是配对两次破坏。双增强图对比最相关的原始来源缺失：GRACE（Zhu 等人，2020，"Deep Graph Contrastive Representation Learning"）和 GraphCL（You 等人，NeurIPS 2020）。**修改：** 添加 GRACE/GraphCL，并改写使该陈述涵盖每个被引用的方法，例如 "...corrupt or mask a single node or subgraph to form views (DGI, BGRL, GRACE, GraphCL, GraphMAE, MaskGAE)"。
- 🟡 警告 **[C.1]** 搜索："plus Roman-empire (22,662 nodes, 0.047) as a negative control \citep{platonov2023critical}"（main.tex 第 242 行）。`platonov2023critical` 放在末尾，读起来像是全部五个异质性数据集的来源，但它只提出了 Amazon-ratings 和 Roman-empire。Wisconsin/Cornell/Texas（WebKB）通常引用 Pei 等人，ICLR 2020（Geom-GCN）。同一段中，WikiCS 给了其原始来源，而 Cora、CiteSeer、PubMed 和 BookHis 只给了 `wang2025generalization` 的发布，这是不一致的。**修改：** 在 "Texas (0.108)" 之后引用 Pei 等人 2020，将 `\citep{platonov2023critical}` 移到 "Roman-empire" 之后，并考虑为 Cora/CiteSeer/PubMed 引用原始来源（例如 Sen 等人，2008），为 BookHis 引用 Yan 等人，NeurIPS 2023，CS-TAG。
- 🔵 信息 **[C.1]** 搜索："and refining via unpaired Sinkhorn-Procrustes"（main.tex 第 359 行）。使用了 Sinkhorn 却没有引用 Cuturi（NeurIPS 2013）。这是可选的，但它是标准的原始来源。
- 🔵 信息 **[C.1]** 搜索："OpenAI emb-3 (text-embedding-3-large)"（main.tex 第 246 行）。这是唯一没有来源的编码器。没有论文，所以考虑加一个带模型文档 URL 的脚注。
- 🔵 信息 **[C.1]** `yu2015daviskahan` 在 references.bib 中但从未被引用。BibTeX 会把它从参考文献列表中丢掉，所以没有危害，但应删除它，或者如果第 106 行或第 433 行的界使用的是 Yu–Wang–Samworth 变体，就引用它。（那里使用的双侧间隙 $\lambda_k^{(S)}-\lambda_{k+1}^{(T)}$ 与原始 Davis–Kahan 形式一致，所以按现状引用 `davis1970rotation` 是正确的。）
- 🔵 信息 **[C.1]** 归于 2026 年 Balestriero & LeCun 预印本的主张只能对照那些论文来核实："This is consistent with the $O(r)$ anchor requirement in \citet{balestriero2026prh}"（第 359 行）和 "Trained to match short Wikipedia sentences against visual photographs"（第 263 行，`balestriero2026platonicreasoning`）。第 5 阶段应予以确认。
- 🟢 通过 **[C.1]** 所有其他引用都支持其所在的句子，并且是原始来源：GCN/GraphSAGE/SEAL/BUDDY（第 72、379 行）、DEAL（第 76、286、379 行，tab12）、Platonic Representation Hypothesis `huh2024platonic`（第 76、388 行）、LEAP（第 87、290、379、500 行，tab14）、Procrustes + Davis–Kahan（第 106、208、433 行）、regularized spectral clustering `qin2013regularized`（第 191 行，恰好是 $(D+\tau I)^{-1/2}A(D+\tau I)^{-1/2}$ 的形式）、Epps–Pulley（第 194 行）、GCV `golub1979gcv`（第 214 行）、WikiCS（第 242 行）、RoBERTa/SBERT/LLM2Vec/Platonic-Wiki-BERT（第 246 行）、GraphSAGE-ColdStart 和 Cold-Brew（第 246、379 行）、ogbn-arxiv `hu2020ogb`（第 296 行）、entropic GW `peyre2016gromov`（第 359 行）、H2GCN、DropoutNet、PinSage、DSSM/采样偏差双塔以及负采样陷阱 `li2023evaluating`（第 379 行）、DeepWalk/LINE/node2vec、Laplacian eigenmaps、APPNP、GIANT、GLEM、TAPE、OFA（第 382 行）、Graph-JEPA（双曲线目标）、SimCLR、BYOL/Barlow Twins/VICReg、spectral contrastive loss（第 385 行），以及 TAG 发布 `wang2025generalization`（第 242、487 行）。

### C.5: \citet 与 \citep

- 🟢 通过 **[C.5]** 我对每个引用命令都应用了删除测试。每个 `\citet` 都是句子成分："from \citet{wang2025generalization}"（第 242 行）、"release of \citet{wang2025generalization}"（第 487 行）、"requirement in \citet{balestriero2026prh}"（第 359 行）、"nuisance lens of \citet{balestriero2026prh}"（第 385 行）、"\citet{huh2024platonic} conjectured" 和 "\citet{balestriero2026prh} proved"（第 388 行）、"The $\sin\Theta$ theorem of \citet{davis1970rotation}"（第 433 行）。每个 `\citep` 都跟在方法或数据集名称之后，或位于分句末尾，去掉后句子仍然合乎语法。
- 🔵 信息 **[C.5]** 第 2 阶段对 "t-Embedding Predictive Architectures (JEPAs)" 的警告是误报。"shows" 的主语是 "Recent theory"，所以此处使用 `\citep` 是正确的（该处的问题属于上面的 C.1）。
- 🔵 信息 **[C.5]** 搜索："(Cold-Brew style structural imputation, \citealp{zheng2022coldbrew})"（第 246 行）。在作者自己的括号内使用 `\citealp` 是正确的 natbib 形式，并避免了嵌套括号。

### C.6: Bib 格式

- 🟢 通过 **[C.6]** 51 个条目中没有任何一个含有 pages、volume、number、publisher、editor、address、month、doi、url、eprint 或 archivePrefix 字段。每个条目只有 title/author/booktitle 或 journal/year。
- 🟢 通过 **[C.6]** 除一个（见下）之外，所有 @inproceedings 中的会议名称都是简短缩写：ICML、CVPR、ICLR、NeurIPS、KDD、EMNLP、COLM、WWW、CIKM、RecSys、IJCAI。所有会议论文都使用 @inproceedings。
- 🟢 通过 **[C.6]** 全部五个 arXiv 条目都是 @article，且带有 `journal = {arXiv preprint arXiv:XXXX.XXXXX}`：`balestriero2026prh`、`balestriero2026platonicreasoning`、`liu2019roberta`、`mernyei2020wikics`、`samy2025leap`。
- 🟡 警告 **[C.6]** 搜索："booktitle = {NeurIPS Datasets and Benchmarks Track}"（`li2023evaluating`）。这是唯一的长会议名称。**修改：** `booktitle = {NeurIPS}`。
- 🟡 警告 **[C.6]** 搜索："journal = {arXiv preprint arXiv:2503.03331}"（`samy2025leap`）。检查 LEAP 是否有正式发表的版本（arXiv 页面可能列出了会议，例如 2024/2025 年的某会议论文集）。如果有，请改为 @inproceedings 并使用该会议。第 5 阶段应予以确认。
- 🟡 警告 **[C.6]** icml2026.bst 会将标题转为句首大写，因此没有加花括号的专有名词会以小写打印。搜索："Proving and Improving the Platonic Representation"（打印为 "platonic"）、"Position: The Platonic Representation Hypothesis"（打印为 "The platonic representation hypothesis"）、"Orthogonal Procrustes Problem"（打印为 "procrustes"）、"Gromov-Wasserstein Averaging"（打印为 "Gromov-wasserstein"）、"Cold Brew: Distilling"（打印为 "Cold brew"）、"using Siamese {BERT}-Networks"（打印为 "siamese"）、"Barlow Twins:"（打印为 "Barlow twins"）、"Open Graph Benchmark:"（打印为 "Open graph benchmark"）。**修改：** 加花括号：`{Platonic}`、`{Procrustes}`、`{Gromov-Wasserstein}`、`{Cold Brew}`、`{Siamese}`、`{Barlow Twins}`、`{Open Graph Benchmark}`。
- 🔵 信息 **[C.6]** `mernyei2020wikics`（arXiv:2007.02901）只出现在 ICML 2020 研讨会（GRL+），而 `liu2019roberta` 没有经同行评审的版本，所以两者保留 arXiv 都是正确的。
- 🔵 信息 **[C.6]** 搜索："journal = {OpenReview Preprint}"（`lecun2022path`）。该立场论文没有 arXiv 或正式发表版本，所以可以接受。如果你愿意，可以使用 `@misc` 并设置 `howpublished = {OpenReview}`。
- 🔵 信息 **[C.6]** 键名与条目不匹配：`skenderi2024graphjepa` 的 `year = {2025}`（TMLR），`gasteiger2019appnp` 列出的是 "Klicpera"（发表时的正确姓名）。两者都不影响输出。
- 🔵 信息 **[C.6]** 第 2 阶段的六个 "eprint/archivePrefix fields" 警告（`balestriero2026prh`、`balestriero2026platonicreasoning`、`lecun2022path`、`liu2019roberta`、`mernyei2020wikics`、`samy2025leap`）是误报。没有任何条目含有这些字段，且都已经使用 `journal = {arXiv preprint ...}`（或 OpenReview）。
- 🔵 信息 **[C.6]** "D9: entries below were written from memory by an AI assistant" 横幅（`% D9 VERIFY`）下的 20 个条目需要在线核实（C.2，第 5 阶段）。它们的格式已经符合 C.6，除了上面的 `li2023evaluating`。

### C.7: 无重复参考文献

- 🟢 通过 **[C.7]** 有 51 个不同的键和 51 个不同的标题。没有任何论文以两个键出现。相近的配对是不同的论文：`davis1970rotation` 与 `yu2015daviskahan`、`balestriero2026prh` 与 `balestriero2026platonicreasoning`、`zhang2018seal` 与 `chamberlain2023buddy`、`li2023maskgae` 与 `li2023evaluating`。每个被引用的键都存在于 bib 中。

### C.8: 引用与文本之间的空格

- 🟢 通过 **[C.8]** main.tex 和各表中所有引用命令之前都有一个空格（`\citealp` 则是 "("）。没有一个紧贴前一个单词，没有使用 `~\cite`，也没有一个直接跟着字母或数字。


## B11: 引用顺序与颜色、附录引用、附录文本、项目文件

审查范围：C.9、C.10、AP.4、AP.5、P.4。阅读的源文件：`paper/main.tex`（全部 513 行）、全部 15 个 `paper/tables/*.tex`、`paper/references.bib`、`paper/icml2026.sty`（hyperref 部分）、`paper/`、`paper/figs/` 和 `paper/tables/` 的文件列表。没有 PDF，因此以下均根据源文件判断。

总计：🔴 2 · 🟡 7 · 🟢 7 · 🔵 6

---

### C.9 同一命令中的多个引用按时间顺序排列

已从 `main.tex` 和 `tables/*.tex` 中提取全部 68 个 `\cite*` 命令，均未跨行。其中 7 个含有多个键，并已对照 `references.bib` 中的 `year` 字段逐一检查：

| 行号 | 命令 | 年份 |
|---|---|---|
| 76 | `\citep{lecun2022path,assran2023ijepa,balestriero2026prh}` | 2022, 2023, 2026 |
| 106 | `\citep{schonemann1966procrustes,davis1970rotation}` | 1966, 1970 |
| 194 | `\citep{epps1983normality,balestriero2026prh}` | 1983, 2026 |
| 379 | `\citep{huang2013dssm,yi2019sampling}` | 2013, 2019 |
| 382 | `\citep{perozzi2014deepwalk,tang2015line,grover2016node2vec}` | 2014, 2015, 2016 |
| 382 | `\citep{chien2022giant,zhao2023glem}` | 2022, 2023 |
| 385 | `\citep{grill2020byol,zbontar2021barlow,bardes2022vicreg}` | 2020, 2021, 2022 |

- 🟢 通过 C.9 — 全部 7 个多键引用都按年份升序排列，没有需要打破的同年并列。这与第 2 阶段一致。
- 🔵 信息 C.9 — 以分开的 `\citep` 命令书写的方法列表，如 "GCN \citep{kipf2017gcn}, GraphSAGE \citep{hamilton2017graphsage}, SEAL \citep{zhang2018seal}, and BUDDY \citep{chamberlain2023buddy}"（第 72 和 379 行）以及 "DGI ... BGRL ... GraphMAE ... MaskGAE"（第 76 和 385 行），也是按时间顺序的。无需处理。

### C.10 引用使用柔和的颜色

- 🟡 警告 C.10 — 导言区中的颜色被覆盖，因此从未生效。第 14–16 行设置了 `\definecolor{citecolor}{HTML}{0071BC}` 和 `\usepackage[...,citecolor=citecolor,linkcolor=linkcolor,urlcolor=citecolor,...]{hyperref}`，然后第 18 行加载了 `\usepackage[preprint]{icml2026}`。加载时，`icml2026.sty`（第 184–197 行）运行 `\hypersetup{ ... linkcolor=mydarkblue, citecolor=mydarkblue, filecolor=mydarkblue, urlcolor=mydarkblue }`，其中 `\definecolor{mydarkblue}{rgb}{0,0.08,0.45}`（约 #001473）。因此编译出的 PDF 中引用、链接和 URL 将显示 ICML 的深海军蓝，而不是预期的 #0071BC。深海军蓝不是规则所禁止的颜色之一（红、粉、浅绿），所以这不算违规，但它接近黑色，使引用难以与正文区分。第 2 阶段的 "🟢 PASS Citation color #0071BC" 只读了导言区，对实际渲染的颜色判断有误。**修改：** 在 `\usepackage[preprint]{icml2026}` 之后添加 `\hypersetup{citecolor=citecolor,linkcolor=linkcolor,urlcolor=citecolor}`，然后在 Overleaf 的 PDF 中检查颜色。
- 🟢 通过 C.10 — 预期的颜色 #0071BC 是指南推荐的柔和蓝色，样式文件的回退颜色不是红、粉或绿。

### AP.4 正文对附录的引用存在，且共享数字一致

#### 引用可解析
- 🟢 通过 AP.4 — 全部 37 个 `\label` 都存在，每个 `\ref` 都可解析。正文使用的附录目标有："Appendix~\ref{app:proofs} contains full proofs of all three"（第 100 行）、"Table~\ref{tab:alignment_ablation} in Appendix~\ref{app:ablation}"（第 208 行）、"an empirical finding (Appendix~\ref{app:ablation})"（第 220 行）、"Appendix~\ref{app:details} lists all training and alignment settings"（第 244 行）、"Appendix~\ref{app:ablation} compares the alignment step"（第 257 行）和 "we train its connector (Appendix~\ref{app:leap})"（第 290 行）。每个目标章节都包含句子所承诺的内容，下列例外情况除外。
- 🔵 信息 AP.4 — `\label{app:leap}` 位于 `\paragraph{LEAP port.}` 之后。段落没有编号，所以 `\ref{app:leap}` 会打印章节号（"Appendix B"），超链接可能跳转到附录 B 的开头而不是 LEAP 段落。这是可以接受的。如果需要直接链接，请把 "LEAP port" 改为 `\subsection`，或者在标签前加 `\phantomsection`。
- 🔵 信息 AP.4 — "Complete Proofs of Theorems 1, 2, and 3"（第 414 行）硬编码了定理编号。它们现在是正确的（`thm:align`、`thm:coldstart` 和 `thm:heterophily` 是仅有的 `theorem` 环境），但如果增加定理就会出错。可以改用 `Theorems~\ref{thm:align}--\ref{thm:heterophily}`。
- 🔵 信息 AP.4 — 第 366 行 "the current pipeline improves over the earlier one by 19\% to 34\% (0.263, 0.198, and 0.255; Table~\ref{tab:alignment_ablation})" 指向附录中的一个表，却没有说明。第 208 行确实写了 "in Appendix~\ref{app:ablation}"。在此处加上 "in Appendix~\ref{app:ablation}" 会对读者有帮助。

#### 正文与附录不一致
- 🔴 不通过 AP.4 — **Amazon-ratings 基线数值。** 正文写道 "zero-toggle GCV-Ridge-Polar raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)"（第 368 行）。附录表 `tables/tab5_v2_ablation.tex` 对同一基线给出 "Unwhitened Stiefel & 0.240 & 0.184 & 0.242 & 0.169"，所以 Amazon 是 **0.169**，0.241/0.169 的增益是 42.6%，而不是 44.3%。**修改：** 核实哪次运行是当前的。然后要么将第 368 行改为 "by 42.6\% ... (0.169 to 0.241)"，要么更正表格；如果这两个数字确实不同，请说明 0.167 来自哪次较早的运行。
- 🔴 不通过 AP.4 — **划分描述在 arXiv 实验之后已经过时。** 附录写道 "All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits across 3 random seeds (5 seeds on WebKB)"（附录 B，"Splits and text encoders"）。正文和 `tab15_chrono_arxiv.tex` 增加了按时间顺序的 ogbn-arxiv 划分："we keep papers up to 2017 as the observed graph, tune on 2018 papers and test on papers from 2019 on"。它不是 70/15/15 的随机划分，其文本是 "SBERT on title and abstract"，而不是来自 `Graph-COM/Text-Attributed-Graphs` 发布版。**修改：** 改为 "All random-split experiments use ..."，并增加一句话说明 arXiv 划分（年份、3 个种子、基于标题和摘要的 SBERT）。
- 🟡 警告 AP.4 — **"lists all training and alignment settings" 的承诺超出了附录 B 的内容。** 第 244 行写道 "Appendix~\ref{app:details} lists all training and alignment settings"。附录 B 涵盖了 PGJ 的 SIGReg-JEPA、双层预测器、GCV-Ridge-Polar、τ0 网格、BadView-SSL、因子对照、无配对 GW 和 LEAP。它没有以下内容的设置：
  - 双塔基线。正文只给出 "loss (InfoNCE, or BCE with 3:1 random negatives), width, learning rate and stopping epoch"，而 "Searching the tower's 8 settings"（第 304 行）和 `tab7_cost.tex`（"the search trains all 8"）从未列出这 8 个设置；
  - DEAL。`tab12_deal.tex` 给出 "learning rate, training length (100 to 800 epochs) and mixing weight"，`tab7_cost.tex` 说 "its search covers 8 settings"，但网格在任何地方都没有给出；
  - Sup-MLP-Link（宽度、学习率、轮数）、GraphSAGE-ColdStart 和 Text-kNN-Struct；
  - 结构维度 k。正文使用 "$k = 128$"（第 182 行，`tab1_main.tex`），`tab2_heterophilic.tex` 使用 "$k=256$ on Amazon-ratings"，第 366 行有 "half of the top 32 adjacency eigenvalues"，第 374 行有 "a 64-dimensional text subspace" 和 "top 64 principal directions"，但附录 B 从未说明每个实验的 k；
  - arXiv 上的 SIGReg-JEPA。正文报告 "SIGReg-JEPA takes 297\,s there ... 11.6M parameters"，但没有给出轮数；
  - 度匹配负样本是如何采样的以及如何打破平局。

  **修改：** 要么将第 244 行改为 "lists \method's training and alignment settings"，要么在附录 B 中增加一个 "Baselines" 段落，给出双塔、DEAL、Sup-MLP 和 GraphSAGE 的网格以及每个实验的 k。
- 🟡 警告 AP.4 — **附录中的 τ0 网格缺少扩展网格。** 附录 B 给出 "$\tau_0 \in \{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}$ is selected strictly on validation cold-start MRR"。正文和各表还使用了最高到 500 的网格："extending the grid to 500 gives 4 wins"（第 292 行，LEAP）、"so here we widen the grid to 500; validation then chooses $\tau_0 = 50$"（第 296 行，arXiv）、"\method's gate uses $\tau_0 \in [0.1, 500]$"（`tab15_chrono_arxiv.tex`）以及 "gate$_{\text{wide}}$ extends that grid to 500"（`tab14_leap.tex`）。**修改：** 在附录 B 中列出扩展网格的取值，并说明其使用位置（LEAP 的 gate$_{\text{wide}}$ 和 arXiv 的 PGJ 门控）。
- 🟡 警告 AP.4 — **BookHis 上的 SIGReg-JEPA 训练长度。** 附录 B 写道 "100 epochs on 41.6k-node BookHis"，少于 "120 epochs on Cora, CiteSeer, and WikiCS"。正文写道 "26\,s and 91\,s for SIGReg-JEPA, which trains longer there"（第 304 行，PubMed 和 BookHis），`tab7_cost.tex` 写道 "SIGReg-JEPA trains longer on PubMed and BookHis"，第 304 行还写道 "SIGReg-JEPA uses a capped number of PPR-walk steps"。附录从未定义一个 epoch 或步数上限，所以读者会看到 BookHis 的轮数更少，却 "训练更久"。**修改：** 在附录 B 中给出每个图的每轮步数或步数上限，以便核实 "longer"。
- 🟡 警告 AP.4 — **正文与附录证明中的定理名称不同。**
  - "\begin{theorem}[Graph Platonic Alignment and Kernel-Mismatch Bound]" 对比 "Proof of Theorem~\ref{thm:align} (Graph Platonic Alignment)"
  - "\begin{theorem}[Cold-Start Link Error and Good-View vs.\ Bad-View Nuisance]" 对比 "Proof of Theorem~\ref{thm:coldstart} (Cold-Start Link Error and Nuisance Leakage)"
  - "\begin{theorem}[Learned Linear Predictor Recovers the Signed Spectrum]" 对比 "Proof of Theorem~\ref{thm:heterophily} (Learned Linear Predictor \texorpdfstring{$P_S$}{P\_S})"

  **修改：** 在证明标题中使用每个定理的准确名称，或去掉括号中的名称。

#### 已核对且一致的数字
- 🟢 通过 AP.4 — 正文和附录都给出的超参数一致：
  - α = 0.85 和最大游走长度 8；
  - M 个随机方向 = 128 个切片；
  - [−5, 5] 上的 Epps–Pulley 积分 = 17 个节点，或 9 个半域节点；
  - 双层预测器中的 λ·L/B = SIGReg 权重 2.0/B；
  - ε 岭 = 0.05；
  - 480 个优化器步数 = "120 epochs of 4 steps"；
  - 初始化标准差 1.0（并给出 "with std 0.5" 作为变体）；
  - BadView：7 个特征 = 对数度 + 6 步返回概率、边丢弃和特征掩码；
  - 无配对 GW：L = 100、r = 16、10 次重启；
  - 在随机非孤立节点对上校准（最多 5,000）；
  - "16 public" 编码器对（16 + 2 个 Platonic-Wiki-BERT 行 = `tab1_main.tex` 中的 18 个），以及 "64 of 64 comparisons" = 16 × 2 个编码器 × {结构, 融合}；
  - LEAP："three changes" = "three ways"；"validation search covers 12 settings" = 2 × 2 × 3；"3{,}925 to 10{,}000 epochs" 符合 "up to 10{,}000 epochs, a checkpoint every 25"；"stops 1{,}000 epochs after" = "40 checkpoints" × 25；
  - BookHis 41,551 个节点 ≈ "41.6k"；Amazon-ratings 24,492 ≈ "24.5k"。
- 🟢 通过 AP.4 — 附录消融中的数字与正文表格一致：
  - "0.261 to 0.402 on LLM2Vec, 54.0\% relative" 与 `tab1_main.tex` 中 PubMed LLM2Vec SIGReg 结构 0.402 相符；
  - "0.542 to 0.564 on WikiCS LLM2Vec" 和 "0.504 to 0.545 on WikiCS OpenAI emb-3" 与加粗的 Spectral-PPR 融合值相符；
  - `tab5` 中 GCV-Ridge-Polar 的 Cora 0.255 和 WikiCS 0.412 与 `tab1` 中 Spectral-PPR SBERT 结构相符；
  - `tab5` 中 Amazon 0.241 与 `tab2` 中 "PPR (structure) & 0.241" 相符；
  - "0.263, 0.198, and 0.255"（第 366 行）和 "19\% to 34\%" 与 `tab5` 以及 `tab2` 中较早的仅结构数值（0.217、0.167、0.191 → +21%、+19%、+34%）相符，"39\% to 69\%" 也相符（0.304、0.232、0.322）；
  - "best on three of six benchmarks (Texas, Cora, WikiCS) and within 0.011 of the best" 与 `tab5`（差距为 0.001、0.011 和 0.004）相符。
- 🔵 信息 AP.4（超出本规则的附录范围，转交数值审查者）— "the EmbTable + GoodView cell reproduces the full SIGReg-JEPA trainer (0.254 versus 0.255 MRR on Cora, 0.291 versus 0.299 on WikiCS)"（第 342 行）。其他地方 SIGReg-JEPA SBERT 结构分数是 0.284 和 0.432（`tab1_main.tex`），或 0.287 和 0.428（`tab6_two_tower.tex`）。正文应说明 0.255 和 0.299 来自哪个 "full trainer" 运行，大概是 480 步预算。

### AP.5 每个附录章节和小节都有说明性文字

- 🟡 警告 AP.5 — 附录 A，"\section{Complete Proofs of Theorems 1, 2, and 3}"，直接进入 "\subsection{Proof of Theorem~\ref{thm:align} (Graph Platonic Alignment)}"，自身没有任何文字。**修改：** 添加一两句话，例如 "This appendix proves Theorems 1–3 under the latent-position graphon model of Section~\ref{sec:theory}; notation follows Section 2."
- 🟢 通过 AP.5 — 三个证明小节（A.1–A.3）都是带方程的散文。附录 B（"Implementation Details and Hyperparameters"）由五个文字段落组成，其中两个属于 "LEAP port"。附录 C（"Alignment-Regularizer Ablation"）有两个描述 `tab5_v2_ablation.tex` 的段落。没有任何章节只有表格或图。

### P.4 没有过时或未使用的文件；没有未使用的 bib 条目

上传文件夹中的文件：`main.tex`、`references.bib`、`icml2026.sty`、`icml2026.bst`、`algorithm.sty`、`fancyhdr.sty`、`figs/`（5 个 PDF + 5 个 PNG）和 `tables/`（15 个 .tex）。没有隐藏文件。

- 🟡 警告 P.4 — 未使用的 bib 条目 `yu2015daviskahan`（"A Useful Variant of the {Davis-Kahan} Theorem for Statisticians"，`references.bib` 第 155 行）。它从未被引用，尽管图 2 图注提到了 "Davis-Kahan bound"。**修改：** 在使用该界的地方引用它（定理 1 的陈述或图 2 图注），或删除该条目。这与第 2 阶段一致。
- 🟢 通过 P.4 — 全部 5 个图 PDF（`fig0_teaser` … `fig4_main_comparison`）都通过 `\includegraphics` 使用，全部 15 个表格文件都通过 `\input` 引入。没有旧的主文件（`paper_v2.tex`、`rebuttal.tex` 之类）。每个 .sty/.bst 都被加载：`algorithm.sty` 由 `\usepackage{algorithm}` 加载，`fancyhdr.sty` 由 `icml2026.sty` 的 `\RequirePackage{fancyhdr}` 加载，`icml2026.bst` 由 `\bibliographystyle{icml2026}` 加载。
- 🔵 信息 P.4 — `figs/` 中的 5 个 PNG 预览（`fig0_teaser.png` … `fig4_main_comparison.png`）没有被引用。按计划，不要把它们放进 Overleaf 上传内容。
- 🔵 信息 P.4 — `tables/tab5_v2_ablation.tex` 是唯一的副本且正在使用，但名称中的 "_v2" 在合作者看来像是旧版本。考虑重命名，例如 `tab5_alignment_ablation.tex`，并更新第 507 行的 `\input`。
- 🔵 信息 P.4 — `references.bib` 第 218–221 行和 20 条 "% D9 VERIFY" 注释是工作笔记（"entries below were written from memory by an AI assistant"）。在第 5 阶段核查完这些条目后将其删除。SUB.3 已涵盖此事，列在此处只是因为合作者可能会觉得它们令人困惑。


## B12 — 图表指南检查 (FG-General, FG-Font, FG-Content, FG-Diagram, FG-Plot)

方法：我查看了每张全分辨率 PNG。对每个 PDF，我读取了页面尺寸 (MediaBox) 和用 `Tf` 设置的每个字号，并阅读了生成脚本 (`scripts/plot_teaser_diagram.py`, `scripts/make_figures.py`, `scripts/plot_main_comparison.py`)。文字的印刷尺寸等于 PDF 字号乘以缩放系数 (LaTeX 宽度 ÷ PDF 宽度)。ICML 2026 设定 `\textwidth` = 487.8 pt，`\columnwidth` = 234 pt，且 `icml2026.sty` 将图注设为 `font=small`，即 **9 pt**。我将绘制的数值与 `tables/tab1_main.tex`、`tab6_two_tower.tex`、`tab2_heterophilic.tex`、`outputs/theory_verification.json` 以及 main.tex 的正文进行了核对。

| 图 | LaTeX 宽度 | PDF 宽度 | 缩放 | 正文主要文字的印刷尺寸 | 最小印刷文字 |
|---|---|---|---|---|---|
| fig0_teaser | \textwidth | 646.7 pt | 0.754 | 7.5–9.4 pt (方框/标签 10–12.5) | 4.1 pt (5.46 的下标/上标)；刻度/τ₀ 标签 5.5–5.9 pt |
| fig2_theory_verification | \textwidth | 958.8 pt | 0.509 | 刻度 4.6 pt (9)，图例 4.2–4.3 pt (8.2–8.5)，标题 5.6 pt (11) | 2.9–3.2 pt (5.74/6.3 的刻度指数) |
| fig4_main_comparison | \textwidth | 1031.3 pt | 0.473 | 刻度 4.5 pt (9.5)，图例 4.0 pt (8.5)，标题 5.0 pt (10.5) | 2.5 pt (P_S、P* 中 5.18 的下标) |
| fig1_alignment_law | \columnwidth | 366.9 pt | 0.638 | 刻度/标签 5.7–6.4 pt (9–10)，图例 5.2–5.4 pt | 3.9 pt (10⁻²⁶ 中 6.16 的上标) |
| fig3_anchor_scaling | 0.84\textwidth | 771.6 pt | 0.531 | 刻度 4.8 pt (9)，图例 4.5 pt (8.4)，标题 5.8 pt (11) | 4.5 pt |

算法：main.tex 中有 `\begin{algorithm}` "Platonic Graph Alignment (\method)" (`\label{alg:platonic}`，第 222 行)。

---

### 图 1：`figs/fig0_teaser.pdf`，图注 "Degree-adaptive fusion, shown with \method's label-free structural score" (`fig:teaser`, \textwidth)

- 🟢 通过 **FG-General**：面板 (a) 展示了完整的打分路径：结构编码器 → s_u，文本 LM → t_u,t_v → 正交 Q，然后两个分数按 w = d_u/(d_u+τ₀) 混合。面板 (b) 展示了权重如何依赖于度数，并附有通俗说明 ("no edges: text only"、"hubs: mostly structure")。读者仅凭图和图注即可理解该方法。
- 🔵 信息 **FG-General**：图注的主要论断 ("it beats a constant mixing weight on every graph we test") 在图中没有视觉证据。可以在面板 (b) 中添加一条常数 w 的线 (例如虚线水平线 w = 0.5)，使其与常数权重的对比一目了然。
- 🟢 通过 **FG-Font**：所有文字均为 ArialMT/Arial-ItalicMT。
- 🔵 信息 **FG-Font**："structure: ⟨P_S s_u, Q t_v⟩" 中的尖括号以及一些数学符号来自 Cmsy10/Cmex10 (Computer Modern，一种衬线字体)。请用 Arial 设置 `mathtext.fontset='custom'`，使括号与其余文字一致。
- 🟡 警告 **FG-Font (size)**：面板 (b) 的刻度标签 (0–30, 0.0–1.0；PDF 中 7.8 pt) 和 "τ₀ = 1.5 / 3 / 8" 标签 (7.28–7.8 pt) 的印刷尺寸**约为 5.5–5.9 pt**，而图注为 9 pt。"closed-form GCV-Ridge-Polar" (8.3 pt) 和 "Structural encoder (JEPA or Spectral-PPR)" (8.4 pt) 的印刷尺寸约为 6.3 pt。下标印刷为 4.1 pt。主要方框文字 (10–12.5 pt → 7.5–9.4 pt) 没有问题。修复：在脚本中将刻度、τ₀ 标签和次要标签提高到至少 10.5–11 pt (印刷 ≥ 8 pt)，或将 figsize (10.2 × 3.6 in) 缩小到接近 7 in 宽。
- 🟢 通过 **FG-Content**：伪代码块 (Algorithm "Platonic Graph Alignment") 存在。teaser 画了一个小图和一个文本文档图标来代表输入。
- 🔵 信息 **FG-Content**：没有具体示例 (例如一篇真实新论文的标题、它在现有节点中排名最高的节点，以及文本和结构各自如何给它打分)。在 teaser 或附录中放一个真实示例，会让 "cold-start" 更具体。
- 🟢 通过 **FG-Diagram (one simple core idea)**：一行，一个想法，没有图例或交叉箭头。
- 🟡 警告 **FG-Diagram (pure black / gray only secondary)**：从节点 u 到融合框的**灰色虚线 "degree d_u" 线和箭头**用 MUTED 灰色绘制 (`plot_teaser_diagram.py` 第 174–176 行)，"degree d_u" 标签也是如此。该路径就是门控，图注称其为 "the paper's main contribution"，因此它不是次要内容。修复：用黑色绘制，实线或虚线均可。
- 🟡 警告 **FG-Diagram (AI look: gray text/divider)**："closed-form GCV-Ridge-Polar" 是灰色文字，并且有一条**浅灰色竖直分隔线** (#CCCCCC，第 179 行) 将 (a) 与 (b) 隔开。指南将灰色文字和灰色分隔线列为 AI-HTML 的特征。修复：将该标签改为黑色 (或移入图注)，并去掉分隔线，因为面板标题和留白已经起到分隔作用。
- 🟢 通过 **FG-Diagram (no bold)**：没有粗体文字。只出现常规和斜体 Arial。
- 🟢 通过 **FG-Diagram (no ALL CAPS, no shadows)**。
- 🟢 通过 **FG-Diagram (thin black borders)**：方框有 1.0–1.05 pt 的黑色边框，图节点有 1.0 pt 的黑色轮廓。
- 🟡 警告 **FG-Diagram (contrast)**：白色的 "Orthogonal Q" 位于浅珊瑚色 (#dc8969) 方框上，对比度低，不同于深靛蓝和蓝色方框。修复：使用更深的填充色，或在浅色填充上使用黑色文字。
- 🟢 通过 **FG-Diagram (short arrows)**：箭头短、黑色、带实心箭头，大致填满间隙。只有灰色的度数路径较长，这是不可避免的，因为它要绕过左侧。
- 🟢 通过 **FG-Diagram (text fits boxes)**：文字适合方框宽度。顶部融合框有些多余的垂直留白，可以接受。
- 🔵 信息 **FG-Diagram**："w ·  structure + (1 − w) ·  text" 在每个 "·" 后多了一个空格。请写作 `$w\cdot$structure`。
- 🟢 通过 **FG-Diagram (density)**：既不稀疏也不拥挤。
- 🟡 警告 **FG-Plot (landscape)**：面板 (b) 的坐标轴接近正方形 (绘图区约 720 × 640 px)。相对于高度，应略微加宽。
- 🔵 信息 **FG-Plot (grid)**：面板 (b) 没有网格。一个淡淡的虚线网格有助于读出给定度数处的 w。刻度 (0, 5, …, 30; 0.0–1.0) 是整数刻度，属于通过项。
- 🟢 通过 **FG-Plot (colors / consistency)**：靛蓝 #483e8c (结构) 和蓝色 #1b76d2 (文本) 都是指南推荐的颜色，且使用一致："structure:" 标签、结构编码器框和 "hubs" 注释都是靛蓝，"text:" 标签、LM 框和 "no edges" 注释都是蓝色。公式 w = d_u/(d_u+τ₀)、Q、P_S 以及 s_u/t_v 的记号与图注和 Eq. (fused score) 一致。

### 图 2：`figs/fig2_theory_verification.pdf`，图注 "Numerical verification of Theorems~\ref{thm:align}--\ref{thm:heterophily}" (`fig:theory`, \textwidth)

- 🟢 通过 **FG-General**：面板标题陈述了结果："(a) Theorem 1: 0/285 Violations"、"(b) … Nuisance Phase Transition"、"(c) … Learned Predictor on Heterophily"。面板 (a) 显示每个点都在等号线之下，因此读者可从图中得到该论断。
- 🔴 不通过 **FG-Font (size)**：该图在 PDF 中宽 13.2 in，印刷为 6.75 in (缩放 0.51)。刻度标签印刷为 **4.6 pt**，图例为 **4.2–4.3 pt**，坐标轴标签约 5 pt，面板标题 5.6 pt，而图注为 9 pt。对数刻度的指数 (10⁻⁴ 等) 印刷约 3 pt。修复：以 figsize ≈ (7, 2.2) 保存，刻度 ≥ 8 pt；或保持尺寸不变，将所有字号加倍 (刻度约 16 pt，标题约 18 pt)。
- 🟡 警告 **FG-Font**：数学文字使用 DejaVuSans/DejaVuSans-Oblique，而其余为 Arial。这在 "(β)"、"(ρ)"、"(h)"、"Threshold β = λ_k = 0.135"、"P_S" 和 "P*(Z)" 中可见，DejaVu 明显更宽。修复：`mathtext.fontset='custom'`，`mathtext.rm/it='Arial'`。
- 🟡 警告 **FG-Plot / numbers vs text, panel (b)**：橙色的 "Bad-View Augmentation SSL" 阶梯**在 β = 0.10 处从 1.0 降至 0.75，位于 β = λ_k = 0.135 处点线阈值的左侧**。因此图中显示在 0.10 < β < 0.135 时 ρ < 1。数据 (`theory_verification.json`) 在 β = 0.10 时 ρ = 1.0，在 β = 0.15 时为 0.75，所以下降发生在这两个值之间。过早下降来自 `ax.step(..., where="pre")`。正文说下降发生 "at β = λ_k = 0.135"。修复：在采样的 β 处画标记，或使用 `where="post"`，或在 λ_k 处画下降。
- 🟡 警告 **FG-General, panel (b)**：第二次下降 (在 β = 0.75 与 0.80 之间由 0.75 → 0.25) 在图注或正文中均未解释，二者只提到 λ_k 处的单一阈值。请用一个从句解释它，否则读者会怀疑它是否与 Theorem 2(b) 矛盾。
- 🟢 通过 **Numbers, panel (c)**：在 h = 0.05 处，图中读数为 Text-Cosine ≈ 0.39、Identity ≈ 0.50、Signed ≈ 0.685、Bilevel ≈ 0.71。这些与图注、正文 (0.393, 0.499, 0.685, 0.711) 及 JSON 相符。
- 🟢 通过 **Numbers, panel (a)**：标题中的 0/285 与图注、正文和 JSON (`n_valid_worlds` 285，0 次违反) 相符。
- 🔵 信息 **Labels**：面板 (b) 标题写作 "Theorem 2b"，而正文写作 "Theorem 2(b)" (`\ref{thm:coldstart}(b)`)。图例写作 "Text-Cosine"，而正文和表格写作 "text cosine"。图例写作 "Bilevel SIGReg + P*(Z)"，而图注写作 "neural bilevel SIGReg + P*(Z) JEPA"。请统一。
- 🟢 通过 **FG-Plot (round ticks)**：面板 (a) 使用对数十倍程 10⁻⁴–10²，(b) 使用 0.2–1.0 和 0.2–0.8，(c) 使用 0.4–0.8 和 0.2–0.8。
- 🟢 通过 **FG-Plot (landscape)**：每个面板约 4.4 × 3.65 in，略宽于高。
- 🟢 通过 **FG-Plot (faint dashed grid)**：三个面板都有。
- 🟢 通过 **FG-Plot (colors / no red-green)**：Okabe-Ito 调色板 (蓝、蓝绿、朱红、橙) 对色觉障碍友好。在 (b) 中，蓝绿与朱红是标准的色盲安全配对。线型和标记也不同 (点线 ×，虚线 ▲，实线 ●/■)。
- 🔵 信息 **FG-Plot**：在面板 (c) 中 h = 0.95 处，Signed、Bilevel 和 Identity 的标记相互重叠 (均 ≈ 0.81)。可以接受，但请在图注中说明，或将它们略微错开。
- 🟢 通过 **FG-Plot (legends)**：图例位于坐标轴下方，不与数据重叠。它们确实占用了很多垂直空间，而在当前字号下，这些空间是浪费的。

### 图 3：`figs/fig4_main_comparison.pdf`，图注 "Main results. (a) Cold-start MRR on all five text-attributed graphs" (`fig:main_bars`, \textwidth)

- 🟢 通过 **FG-General**：在面板 (a) 中，每个图的深色柱都高于灰色的 text cosine 柱，因此读者一眼就能看出融合优于文本。
- 🟡 警告 **FG-General, panel (b)**：图注的结论是 "so the gain comes from the fusion rule"，但面板 (b) 只显示 text cosine、two-tower fused 和 SIGReg fused。没有未融合的 two-tower ("Alone": 0.366–0.516) 或固定 w 的柱，图就无法表明是融合带来了增益。修复：添加一个 "Two-tower, alone" 柱 (Table tab:two_tower 第 4 列)，或弱化该从句。
- 🔴 不通过 **FG-Font (size)**：该图在 PDF 中宽 14.4 in (1031 pt)，印刷为 6.75 in (缩放 0.47)。刻度标签 (9.5 pt) 和数据集名称印刷为 **4.5 pt**，图例 (8.5 pt) 为 **4.0 pt**，面板标题 (10.5 pt) 为 5.0 pt，7.4–7.8 pt 的文字为 3.5–3.7 pt，"P_S" 和 "P*" 中的下标为 **2.5 pt**，而图注为 9 pt。这是全文最严重的字号问题。修复：以约 7 in 宽构建 (`figsize=(7.2, 2.2)`)，刻度 ≥ 8 pt，或将所有字号加倍。
- 🟡 警告 **FG-Font**：在面板 (c) 中，"Signed P_S, fused" 和 "Bilevel P*, fused" 以 STIXGeneral (一种衬线字体) 渲染 P_S 和 P*。修复：将 mathtext 设为 Arial。
- 🟢 通过 **Numbers, panel (a)** 对照 `tab1_main.tex` (每个图中最强的编码器)：每个柱都相符。Cora OpenAI：0.365/0.353/0.443/0.434。CiteSeer OpenAI：0.461/0.369/0.521/0.512。PubMed RoBERTa：0.377/0.391/0.489/0.496。BookHis RoBERTa：0.369/0.401/0.511/0.503。WikiCS LLM2Vec：0.319/0.495/0.521/0.564。这些也与正文的 "0.564 MRR" 和 "0.369 … versus 0.461 on CiteSeer OpenAI emb-3" 相符。
- 🟢 通过 **Numbers, panel (b)** 对照 `tab6_two_tower.tex`：全部 21 个柱都相符 (例如 Cora 0.341/0.384/0.397，PubMed 0.382/0.496/0.472，WikiCS LLM2Vec 0.319/0.557/0.522，BookHis 0.314/0.484/0.461)。图注的 "within 0.014" 成立 (最大差距 0.397 − 0.384 = 0.013)。
- 🟢 通过 **Numbers, panel (c)** 对照 `tab2_heterophilic.tex`：Wisconsin 0.121/0.217/0.304/0.287，Cornell 0.129/0.167/0.232/0.212，Texas 0.104/0.191/0.322/0.240。误差棒与 ±std 值相符 (例如 Wisconsin signed 0.304 ± 0.110 → 0.19–0.41)。
- 🟡 警告 **Caption vs figure, panel (a)**："structure alone trails text cosine on the sparse citation graphs"。在该面板中，PubMed (同样是引文图) 的 structure 0.391 > text 0.377。正文将 "sparse citation graphs" 定义为平均度数 1.7–3.1，即 Cora 和 CiteSeer，但只看图的读者会把 PubMed 也算进去。修复：写作 "on Cora and CiteSeer"。
- 🔵 信息 **Numbers**：Cora SBERT fused SIGReg 在面板 (b) 和 Table tab:two_tower 中为 0.397，但在 Table tab:main_results 中为 0.401 (不同的运行)。图注引用了正确的表，所以这只是一个说明。
- 🟡 警告 **FG-Plot (consistent labels)**：x 轴刻度标签写作 "OpenAI-3" (面板 a 和 b)，而正文和每个表都写作 "OpenAI emb-3"。修复：在图中使用 "OpenAI emb-3"。
- 🟡 警告 **FG-Plot (consistent colors across panels)**：同一种颜色在不同面板中含义不同。浅紫色在 (a) 中是 "SIGReg-JEPA, structure only"，但在 (c) 中是 "Earlier pipeline, structure only"。蓝色 #1b76d2 在 (a) 中是 "Spectral-PPR, fused"，但在 (c) 中是 "Bilevel P*, fused"。深靛蓝在 (a)/(b) 中是 "SIGReg-JEPA, fused"，但在 (c) 中是 "Signed P_S, fused"。修复：为 (c) 使用独立的色调，或在图注中说明颜色按面板区分。
- 🔵 信息 **FG-Plot**：面板 (a) 没有误差棒，而 (b) 和 (c) 显示 ±1 std。为保持一致，请在 (a) 中添加，或在图注中写 "means only"，图注目前已部分做到。
- 🟢 通过 **FG-Plot (round ticks)**：0.0–0.7 和 0.0–0.6，步长 0.1。
- 🟢 通过 **FG-Plot (landscape)**：所有面板都宽于高。
- 🟢 通过 **FG-Plot (sharp bars)**：柱为直角。
- 🟢 通过 **FG-Plot (colors deliberate / no red-green)**：颜色为灰色、浅靛蓝与深靛蓝 #483e8c、蓝色 #1b76d2 和珊瑚色 #dc8969，均来自指南的推荐集合。
- 🟢 通过 **FG-Plot (grid)**：淡淡的水平网格线，适合柱状图。
- 🟡 警告 **FG-Plot (legend vs grid/data)**：图例没有边框。(c) 中 0.5 的网格线穿过文字 "Signed P_S, fused"，(b) 中 0.6 的网格线触及 "Two-tower, fused"。在 (a) 中，图例恰好终止于 WikiCS 柱 (0.564) 的左侧。修复：`legend(frameon=True, facecolor='white', edgecolor='none')`，或将图例移到空闲的条带。
- 🔵 信息 **Export**：两个脚本写入同一个文件 (`scripts/plot_main_comparison.py` 为 300 dpi，`scripts/plot_full_table1_summary.py` 为 200 dpi，面板不同)。当前文件与 `plot_main_comparison.py` 相符。运行另一个脚本会悄悄地用旧设计覆盖它。

### 图 4：`figs/fig1_alignment_law.pdf`，图注 "Across all 60 combinations of dataset, text encoder, and structural encoder" (`fig:alignment_law`, \columnwidth)

- 🟢 通过 **FG-General**：散点、拟合线和 r 框能立即显示相关性，三角形明显形成图注所述的独立低位簇。
- 🟡 警告 **Figure vs text consistency**：统计框打印 "**p = 3.3 × 10⁻²⁶** (n = 60)"。图注说 "Points share datasets, encoders, and splits, so the coefficients are descriptive"，正文说 "we treat these coefficients as descriptive rather than as significance tests"。图中出现 p 值与该声明相矛盾。修复：删除 p 行，保留 r、ρ 和 n。
- 🔴 不通过 **FG-Font (size)**：该图以 \columnwidth (234 pt) 印刷，来自 366.9 pt 的 PDF (缩放 0.64)。刻度标签和坐标轴标签 (9–10 pt) 印刷为 **5.7–6.4 pt**，标记和 Dataset 图例 (8.2–8.8 pt) 为 **5.2–5.6 pt**，10⁻²⁶ 中的指数为 3.9 pt，而图注为 9 pt。修复：以 figsize ≈ (3.4, 2.4) in 构建，或在当前尺寸下将所有字号提高到约 13–14 pt。
- 🟡 警告 **FG-Font**：统计框 ("Pearson r = 0.926 / Spearman ρ = 0.846 / p = …") 主要是 DejaVuSans 数学字体，而刻度和标签是 Arial，所以该框看起来像另一种字体。修复：mathtext 自定义为 Arial。
- 🟢 通过 **Numbers**：r = 0.926、ρ = 0.846 和 n = 60 与图注和正文相符。样本内选择的论断 (最佳 Mutual-10NN 编码器也有最佳 MRR) 就我能读到的内容而言成立：WikiCS 的方块和圆圈，以及 Cora 的方块和圆圈，其 x 最高的点在 y 上也最高。
- 🔵 信息 **Numbers**：good-view 的 y 值低于 Table tab:main_results (例如最上方的 WikiCS SIGReg 方块 ≈ 0.43，而 Table 1 中为 0.495–0.497)。图注对此作了解释 ("run with the earlier aligner")，因此没有问题，但与 Table 1 对照的读者可能会感到困惑。
- 🟡 警告 **FG-Plot (colors)**：PubMed (橙色 #E69F00) 和 WikiCS (朱红 #D55E00) 在此标记大小下很难区分，尤其是在 x ≈ 0.15–0.21 附近，那里一个橙色的 WikiCS 圆圈 (0.147, 0.22) 和一个 WikiCS 方块 (0.168, 0.15) 位于 PubMed 簇附近。修复：将 PubMed 换成明显不同的色调 (例如深灰或 #483e8c)，或直接标注各簇。
- 🟢 通过 **FG-Plot (no red-green)**：CiteSeer 的绿色和 WikiCS 的朱红是 Okabe-Ito 色盲安全配对，标记形状增加了第二个通道。
- 🟢 通过 **FG-Plot (round ticks)**：x 从 0.00 到 0.40，步长 0.05；y 从 0.0 到 0.5，步长 0.1。
- 🟢 通过 **FG-Plot (landscape)**：1530 × 1075 px，约 1.4:1。
- 🟢 通过 **FG-Plot (faint dashed grid)**：存在。
- 🟢 通过 **FG-Plot (legends not overlapping data)**：标记图例在坐标轴上方，Dataset 图例在空旷的右下区域，统计框在空旷的左上区域。
- 🟢 通过 **FG-Plot (labels)**："Spectral-PPR"、"SIGReg-JEPA"、"BadView-SSL" 和 "Mutual-10NN" 与正文和表格相符。

### 图 5：`figs/fig3_anchor_scaling.pdf`，图注 "Anchor-count scaling from zero paired nodes" (`fig:anchors`, 0.84\textwidth)

- 🟢 通过 **FG-General**：面板 (a) 的曲线在 m = 128 与 256 之间越过虚线的 text cosine 线。面板 (b) 对照点线的随机水平线，显示了从 m = 0 到 m = 16 的跃升，因此两个论断都可见。
- 🟡 警告 **FG-General / claim strength**：面板 (b) 的标题 "Symmetry Breaking: 16 Anchors Lock In Rotation Q" 说得比正文更多。正文说该结果 "shows that useful directions are recovered in a low-dimensional subspace, not that the full k-dimensional map is identified"。修复：重新命名标题，例如 "(b) 16 anchors break the symmetry of unpaired alignment"。
- 🔴 不通过 **FG-Font (size)**：该图以 0.84 × 487.8 = 409.8 pt 印刷，来自 771.6 pt 的 PDF (缩放 0.53)。刻度标签印刷为 **4.8 pt**，图例为 **4.5 pt**，坐标轴标签 5.3 pt，面板标题 5.8 pt，而图注为 9 pt。修复：以约 5.7 × 1.9 in 构建，刻度 ≥ 8 pt，或使用 \textwidth 和更大的字号。
- 🔵 信息 **FG-Font**：全图使用 Arial-Regular，仅斜体的 m 和 Q 使用 DejaVuSans-Oblique。这是一处小的不一致，用与其他图相同的 mathtext 设置即可修复。
- 🟢 通过 **Numbers**：Text-Cosine (LLM2Vec) 虚线约 0.32，Text-Cosine (SBERT) 约 0.233，与 Table tab:main_results (0.319, 0.233) 相符。在 m = 256 处，LLM2Vec ≈ 0.34 > 0.32，SBERT ≈ 0.243 > 0.233，支持 "256 anchors beat text cosine for both"。在 m = 16 处，ROC-AUC 约为 0.70 (Cora OpenAI)、0.71 (Cora SBERT) 和 0.75 (WikiCS)，与 "0.70 to 0.75" 相符。
- 🟡 警告 **Caption vs figure**：图注说 m = 16 将 ROC-AUC "from chance (0.50)" 提升，但在 m = 0 (GW) 时，绘制的 ROC-AUC 约为 0.53–0.56，高于随机线。修复：写作 "from near chance (0.53–0.56)"。
- 🔵 信息 **Numbers**：m = 256 处 SBERT 的优势只有约 0.01 MRR，而标题 "(a) WikiCS: 256 Anchors (3.1%) Beat Full-Text Cosine" 将其呈现为明确的胜利。考虑在图注中报告该差值或误差棒。
- 🔵 信息 **Numbers**：m = All 的值 (LLM2Vec ≈ 0.48，SBERT ≈ 0.39) 低于 Table 1 的仅结构分数 (0.495, 0.432)，因为该实验使用更简单的 low-anchor 对齐器。正文已说明，但图注没有。请在图注中加入 "simpler low-anchor aligner"。
- 🟡 警告 **FG-Plot (colors)**：在 (b) 中，朱红 #D55E00 的 Cora (OpenAI emb-3) 和橙色 #E69F00 的 Cora (SBERT) 色调接近，并且它们的线在 m = 16 到 256 之间重叠。修复：为其中一个使用明显不同的颜色，例如 #483e8c 或灰色。
- 🟢 通过 **FG-Plot (round ticks)**：(a) 使用 0.0–0.5，步长 0.1；(b) 使用 0.5–0.9。x 类别为 0 (GW)、16、…、256、All。
- 🟢 通过 **FG-Plot (landscape)**：每个面板约 5.3 × 3.65 in。
- 🟢 通过 **FG-Plot (faint dashed grid)**：存在。
- 🟢 通过 **FG-Plot (legends not overlapping)**：图例位于坐标轴下方。
- 🟢 通过 **FG-Plot (labels)**："OpenAI emb-3"、"LLM2Vec" 和 "SBERT" 与表格相符。图例写作 "Text-Cosine"，带连字符且首字母大写，而正文写作 "text cosine"。这是小问题；请与其他图统一。
- 🔵 信息 **Layout / FG-Font**：在 0.84\textwidth 下，该图在行内留下约 1 in 的空白。以完整的 \textwidth 和更大的字号构建，可以填满该行，并有助于解决字号问题。

---

### 跨图问题

- 🔴 不通过 **FG-Font (size), all plots**：五张图中有四张的刻度和图例印刷约为 4–6 pt，约为 9 pt 图注字号的一半。每个脚本都以 10–14 in 宽绘制，LaTeX 再将结果缩放到 3.25–6.75 in。一个修复可涵盖全部四张：以最终印刷宽度绘制 (全宽 7 in，单栏 3.4 in)，字号 8–9 pt。
- 🟡 警告 **FG-Font, all plots**：数学文字回退到 DejaVu Sans、STIX 或 Computer Modern，而其余为 Arial。在共用的 rcParams 中一次性设置 `mathtext.fontset='custom'`，`mathtext.rm='Arial'` 和 `mathtext.it='Arial:italic'`。
- 🟡 警告 **Labels**："Text-Cosine" (图 2、5)、"Text cosine" (图 3) 和 "text cosine" (正文和表格) 互不一致，"OpenAI-3" (图 3) 与 "OpenAI emb-3" (正文) 也是如此。请为每个选定一种写法。

### 计数

- 🔴 不通过：5 (图 2–5 的印刷文字尺寸，加上跨图汇总的同一问题)
- 🟡 警告：22
- 🟢 通过：43
- 🔵 信息：15


## B13 — 表格 (图表指南：表格与图注)

范围：`paper/tables/` 中的全部 15 个文件，依据源文件判断 (未看 PDF)。规则：FG-Table-Lines, FG-Table-Spacing, FG-Table-Width, FG-Table-Bold, FG-Caption-Detail / position。

**字号如何估计。** 本机没有 LaTeX，因此表格的自然宽度是根据 `\footnotesize` (8 pt) 下 Times-Roman AFM 字形宽度，加上每列 `2·\tabcolsep` 估算的，忽略 `\multicolumn` 表头。目标：`\columnwidth` = 234 pt，`\textwidth` = 487.8 pt (来自 `icml2026.sty`)。ICML 图注为 `font=small` (9 pt)。估计的误差约为 ±10%。请在编译后的 PDF 中核对。

| 文件 | 自然宽度 (估计) | 目标 | `\resizebox` 缩放 | 表格有效字号 |
|---|---|---|---|---|
| tab1_main | 497 pt | 488 | 0.98 | ~7.9 pt |
| tab2_heterophilic | 300 pt | 234 | 0.78 | ~6.2 pt |
| tab3_cross_graph | 321 pt | 234 | 0.73 | ~5.8 pt |
| tab4_badview_factorial | 362 pt | 234 | 0.65 | ~5.2 pt |
| tab5_v2_ablation | 331 pt | 488 | 无 | 8 pt |
| tab6_two_tower | 393 pt | 234 | 0.60 | ~4.8 pt (括号内容 ~3.6 pt) |
| tab7_cost | 451 pt | 488 | 无 | 8 pt |
| tab8_degree_breakdown | 305 pt | 488 | 无 | 8 pt |
| tab9_degree_matched | 230 pt | 234 | ~1.02 | ~8.1 pt |
| tab10_gate_ablation | 443 pt | 488 | ~1.10 (放大) | ~8.8 pt |
| tab11_webkb_signed | 334 pt | 234 | 0.70 | ~5.6 pt |
| tab12_deal | 416 pt | 488 | 无 | 8 pt |
| tab13_gate_candidates | 468 pt | 488 | ~1.04 (放大) | ~8.3 pt |
| tab14_leap | 474 pt | 488 | ~1.03 | ~8.2 pt |
| tab15_chrono_arxiv | 217 pt | 234 | 无 | 8 pt |

**全部 15 个表格都通过的检查**
- 🟢 通过 **FG-Table-Lines**：没有表格的列规格中含 `|`、`\vline` 或 `\hline`。全部使用 booktabs。唯一的 `|` 字符出现在 tab11 的数学式 `$|\lambda|$` 中。
- 🟢 通过 **FG-Caption-Position**：在全部 15 个文件中，`\caption` 都位于 `\begin{tabular}` 之前，且 `icml2026.sty` 设置了 `\captionsetup[table]{position=above}`。这遵循会议要求 (ICML 要求图注置于表格上方)，而非指南一般偏好的图注置于下方。
- 🟢 通过 **FG-Table-Bold (no rows or headers)**：任何地方都没有表头单元格、行标签或整行加粗。
- 🔵 信息 **FG-Table-Spacing**：只有 tab1、tab2 和 tab5 设置了 `\arraystretch`，且三者都设为 0.92。其余使用默认的 1.0 配合 `\footnotesize`。指南的良好示例使用 1.1，MAE 的 `\tablestyle{4pt}{1.05}` 使用 1.05。
- 🟡 警告 **FG-Table-Width (all tables except tab15)**：每个数值列都是 `r`，因此每个表头都是右对齐而不是在其数字上方居中，并且列宽随表头长度而变，而不是相等。修复：使用指南中的 `x{..}` 固定宽度居中列类型 (`\newcolumntype{x}[1]{>{\centering\arraybackslash}p{#1pt}}`)，或对数值列使用 `c`。下面各表小节只列出最严重的情形。
- 🟡 警告 **FG-Caption-Detail (bold)**：使用了粗体的 12 个表格，图注中都没有说明粗体标记什么。大多数是对每行或每个行组中的最佳值加粗，而不是按列 (指南的默认做法)。具体发现见下文。

---

### tab1_main.tex (Table 1，主要结果，`table*`)

- 🟢 通过 FG-Table-Lines：`\begin{tabular}{llrrrrrr}`。
- 🟡 警告 FG-Table-Spacing：`\renewcommand{\arraystretch}{0.92}` 在 `\footnotesize` 之上把行距压到默认值以下。缩放系数约为 0.98，因此字号保持在约 7.9 pt，这没有问题。修复：使用 1.05–1.1。该表有余地，因为它是全宽浮动体。
- 🟡 警告 FG-Table-Width：`Spectral-PPR (structure / fused)` 把两个数字放在一个单元格里，所以该列的宽度约为其他列的两倍，违反了指南的等宽规则。它也破坏了与拆分开的 SIGReg 列之间的对称性。修复：在 `\multicolumn{2}{c}{Spectral-PPR}` 下将其拆分为两列，子表头为 Structure 和 Fused。对 SIGReg 也这样做，这样可以去掉很长的表头 `SIGReg (structure)`。
- 🟢 通过 FG-Table-Bold：我检查了全部 18 行。粗体始终是该行的最大值，并且并列时两边都加粗 (`0.416 & 0.272 / \textbf{0.416}`，Cora RoBERTa；`0.496 & 0.301 / \textbf{0.496}`，CiteSeer RoBERTa)。
- 🟡 警告 FG-Caption-Detail：未定义粗体。请添加 "Bold: best per row."。符号 `$k=128$` 没有解释 (大概是嵌入维度)。
- 🟡 警告 FG-Caption-Detail："on every public Cora and CiteSeer row" 不清楚。"Public" 显然指除 Platonic-Wiki-BERT 以外的所有编码器，其中 Cora 的 structure 0.131 > text 0.103。修复："on every Cora and CiteSeer row except the Platonic-Wiki-BERT controls"。
- 🟢 通过 图注一致性："smallest margin 0.045, CiteSeer SBERT" 正确 (0.483 − 0.438)。融合分数在每一行都优于 Sup-MLP 和 BadView-SSL，以及在 PubMed SBERT 上仅结构分数落后于文本，这些论断也都成立。
- 🔵 信息：只对合并单元格的一部分加粗 (`0.505 / \textbf{0.564}`) 比单独一列更难扫读。

### tab2_heterophilic.tex (Table 2，单栏)

- 🟢 通过 FG-Table-Lines：`{llrr}`。
- 🟡 警告 FG-Table-Spacing：`\arraystretch{0.92}` 与约 0.78 的 `\resizebox{\columnwidth}` 相结合，得到约 6.2 pt 的文字，约为 9 pt 图注的三分之二。宽度来自诸如 `PPR, earlier, manual whitening (fused)` 之类的标签。修复：缩短方法标签 (例如 "PPR, manual whitening†")，将细节移入图注，然后将 `\arraystretch` 恢复到 ≥1.0。
- 🟡 警告 FG-Table-Width：包含 `0.121 $\pm$ 0.023` 单元格的 `r` 列使表头 MRR 和 ROC-AUC 紧靠右侧。请居中。
- 🟢 通过 FG-Table-Bold：我检查了全部 8 个粗体单元格，每个都是其数据集分组内该列的最佳值 (例如 Cornell text cosine 的 ROC-AUC `\textbf{0.871} $\pm$ 0.185`)。
- 🔵 信息 FG-Table-Bold：在 `\textbf{0.815} $\pm$ 0.006` (Amazon) 中，加粗的值与 0.814 和 0.813 相差在 0.002 之内，远在标准差之内。考虑将三者都加粗，或都不加粗。
- 🟡 警告 FG-Caption-Detail：`Dataset (hom.)` 没有说明该数字是同配率，也没有说明用的是哪种同配度量。`$\pm$` 未定义 (是跨种子的标准差吗？)。`Bilevel + $P^\star$` 在图注中未定义。粗体未定义。
- 🟢 通过 图注一致性："39\% to 69\%" (0.304/0.217 = 1.40，0.232/0.167 = 1.39，0.322/0.191 = 1.69)、"19\% to 34\%" (对照 Table 5：0.198/0.167，0.255/0.191) 以及 "0.615 ... 0.819 ... 0.835" 都与表格相符。
- 🟡 警告 图注/内容一致性：同一配置在 Table 11 中有不同的值。这里 Wisconsin 为 `\textbf{0.304} $\pm$ 0.110`，Cornell 为 `\textbf{0.232} $\pm$ 0.083`。Table 11 的 signed \method 行给出 0.306 ± 0.107 和 0.226 ± 0.072。两个图注都描述的是采用 signed $P_S$ 和度数自适应融合的 GCV-Ridge-Polar，5 个种子，100 个负样本。修复：使用同一次运行，或说明二者为何不同。

### tab3_cross_graph.tex (Table 3，单栏)

- 🟢 通过 FG-Table-Lines：`{llrrrrrrrr}`。
- 🟡 警告 FG-Table-Spacing：有 10 列，`\tabcolsep` 为 2.5pt，`\resizebox{\columnwidth}` 将其缩放约 0.73，约为 5.8 pt。修复：将编码器放入行标签，例如 "Cora→CiteSeer (SBERT)"，或用箭头合并配对列，或将该表移到 `table*`。
- 🟡 警告 FG-Table-Width：列宽随表头而变 (`Centered` 和 `Random` 对比 `Ret.`)。请使用等宽居中列。
- 🟢 通过 FG-Table-Bold：每个粗体值都是其行的最大值 (检查了 6 个中的 6 个，例如 `0.394 & \textbf{0.396}`)。
- 🟡 警告 FG-Caption-Detail：未定义粗体 ("best per row")。
- 🟢 通过 图注一致性：每个 Ret. 值都等于 $Q_{src}/Q_{tgt}$ (99, 96, 83, 76, 83, 93%)。text cosine 在每一对上都优于两种映射的论断成立。
- 🔵 信息："$Q_{\mathrm{src}}$ is close to source-text PCA" 对 WikiCS→Cora 而言说得较宽松，其数值为 0.298 和 0.337。

### tab4_badview_factorial.tex (Table 4，单栏)

- 🟢 通过 FG-Table-Lines：`{lrrrr}`。
- 🔴 不通过 FG-Table-Spacing：`\resizebox{\columnwidth}` 将表格缩放约 0.65，因此文字接近 5.2 pt，不到图注字号的 60%。原因是很长的行标签 `AnonGCN + BadView (original BadView-SSL)` 加上 ± 单元格。修复：缩短标签 (例如 "AnonGCN + Bad (=BadView-SSL)")，将标准差移入图注 ("std ≤ 0.016")，或将该表移到 `table*`。
- 🟡 警告 FG-Table-Width：MRR 列包含 `0.035 $\pm$ 0.004`，而 AUC 列只有裸值 `0.674`，所以数值列的宽度差异很大。
- 🟢 通过 FG-Table-Bold：4 个粗体单元格中的每一个都是其列的最大值 (`\textbf{0.254}`，`\textbf{0.866}`，`\textbf{0.303}`，`\textbf{0.908}`)。
- 🔵 信息 FG-Caption-Detail：未定义粗体 (每列最佳)。
- 🟡 警告 FG-Caption-Detail：图注说 "mean $\pm$ std over 3 seeds"，但 AUC 列没有显示标准差。图注也没有定义 AnonGCN、EmbGCN、EmbTable、GoodView 或 BadView。
- 🔵 信息："original BadView-SSL" 行给出 Cora 0.035 和 WikiCS 0.056。Table 1 的 BadView-SSL SBERT 值为 0.024 和 0.045。差距可能由匹配的训练器解释；请说明。

### tab5_v2_ablation.tex (Table 5，附录，`table*`)

- 🟢 通过 FG-Table-Lines：`{lrrrrrr}`。
- 🟡 警告 FG-Table-Spacing：`\renewcommand{\arraystretch}{0.92}` 压缩了行距。没有缩放，所以字号保持 8 pt。
- 🟡 警告 FG-Table-Width：表头右对齐。该表在 488 pt 的浮动体中约 331 pt 宽，所以更宽的居中列可以填满空间。
- 🟢 通过 FG-Table-Bold：6 个粗体单元格中的每一个都是其列的最大值 (0.264, 0.209, 0.255, 0.245, 0.255, 0.412)。
- 🟢 通过 图注一致性："best on three of six benchmarks and within 0.011 of the best on the other three" 正确 (差距为 0.001、0.011 和 0.004)。"0.181 vs.\ 0.241" 也正确。
- 🔵 信息 FG-Caption-Detail：未定义粗体。图注没有指明 Cora 和 WikiCS 列的结构编码器，尽管其值与 Table 1 中的 Spectral-PPR SBERT 相符。

### tab6_two_tower.tex (Table 6，单栏)

- 🟢 通过 FG-Table-Lines：`{llrrrrrrr}`。
- 🔴 不通过 FG-Table-Spacing：有 9 列，其中两列含有 `\scriptsize(0.610 / 0.934)` 括号内容。`\resizebox{\columnwidth}` 将表格缩放约 0.60，所以正文约 4.8 pt，括号内容约 3.6 pt，分别约为 9 pt 图注的一半和不到一半。修复：改为 `table*`，或将 Hits@10/ROC-AUC 括号内容移入附录表，或去掉 Encoder 列。
- 🟡 警告 FG-Table-Width：由于括号内容，`Fused (degree)` 和 SIGReg 的 `Fused` 列约为其他列的两倍宽。
- 🟢 通过 FG-Table-Bold：每个粗体值都是其行的最大值 (检查了 7 行)。CiteSeer SBERT 的并列 (`\textbf{0.483} ... & \textbf{0.483}`) 两边都加粗。
- 🟡 警告 FG-Caption-Detail：未定义粗体 ("best per row")。其他列和 $^{\ast}$ 标记定义良好。
- 🟡 警告 图注一致性：图注说 "on the Table~\ref{tab:main_results} splits"，但 SIGReg-JEPA 的值与 Table 1 不同。Cora SBERT 的 structure/fused 在这里是 `0.287` / `0.397`，在 Table 1 中是 0.284 / 0.401。CiteSeer SBERT 为 `0.310` / `0.483`，对比 0.322 / 0.486。WikiCS SBERT 为 `0.428` / `0.456`，对比 0.432 / 0.458。"Rerun together in one script" 可能是原因；请直接说明这些 SIGReg-JEPA 数值来自重新运行，与 Table 1 略有不同。
- 🟢 通过 图注论断："within 0.014 MRR ... on Cora and CiteSeer" 成立 (最大差距为 0.013)，且 tower 在 PubMed、WikiCS 和 BookHis 上优于 SIGReg-JEPA。

### tab7_cost.tex (Table 7，`table*`)

- 🟢 通过 FG-Table-Lines：`{lrrrrrr}`。
- 🔵 信息 FG-Table-Spacing：默认行距，8 pt，无缩放。该表约 451 pt，可放入 488 pt。
- 🟡 警告 FG-Table-Width：包含 `169{,}343 / 369{,}033` 之类单元格的 `Nodes / observed edges` 行决定了每一列的宽度，所以计时数字右对齐在很宽的列中。修复：将其拆成两行，"Nodes" 和 "Observed edges"。
- 🟢 通过 FG-Table-Bold：没有粗体。该表报告成本，没有按列取最佳的论断。
- 🟢 通过 FG-Caption-Detail：图注很详细 (硬件、±、计时范围、"Best setting" 和 "8-setting search"、参数)。

### tab8_degree_breakdown.tex (Table 8，`table*`)

- 🟢 通过 FG-Table-Lines：`{llrrrrrrr}`。
- 🔵 信息 FG-Table-Spacing：默认行距，8 pt，无缩放，在全宽浮动体中约 305 pt。
- 🟡 警告 FG-Table-Width：表头右对齐。`Overall` 列把计数 (`3{,}268`) 与 MRR 混在一起。图注对此作了解释，但单独设一个 "n edges" 列会更清晰。
- 🟢 通过 FG-Table-Bold：我检查了全部 28 个粗体单元格。每个都是其数据集内该列中 Text、Structure 和 Fused 里的最佳者 (例如 `\textbf{0.596}`，CiteSeer 8–15 Structure)。
- 🟡 警告 FG-Caption-Detail：未定义粗体 ("best per column within each dataset")。
- 🔵 信息：CiteSeer 的占比 `21\% & 22\% & 27\% & 20\% & 9\% & 3\%` 因舍入而合计为 102%。
- 🟡 警告 图注一致性：图注说 "Table~\ref{tab:main_results} splits and 500 random negatives"，但若干 Overall 值与 Table 1 和 Table 6 不同。PubMed fused 为 `0.455`，对比 0.472；PubMed structure 为 `0.352`，对比 0.362。CiteSeer structure 为 `0.313`，对比 Table 1 中的 0.322 和 Table 6 中的 0.310。Cora text 为 `0.342`，对比 0.341。如果是汇总 (或不同的边数上限) 解释了差距，请在图注中说明。
- 🟢 通过 图注论断：structure 从约 $d_u$ = 4 (Cora、CiteSeer)、8 (PubMed) 和 16 (WikiCS) 起优于 text。Fused 在低度数分桶中落后于 text。

### tab9_degree_matched.tex (Table 9，单栏)

- 🟢 通过 FG-Table-Lines：`{lrrrr}`。
- 🔵 信息 FG-Table-Spacing：缩放约 1.0 (≈8 pt)，默认行距。
- 🟡 警告 FG-Table-Width：每个单元格都塞入两个数字 (`0.150 / 0.095`)，使得沿列比较数值很困难。修复：在每种方法下用两个子列 Random 和 Matched，或改用 `table*`。
- 🟡 警告 FG-Table-Bold：只对 matched 值加粗，如 `0.593 / \textbf{0.595}`。每行中最佳的 random 值 (Fused：0.593, 0.700, 0.670, 0.618) 没有加粗。修复：两半都对最佳值加粗，或在图注中说明粗体标记的是最佳 matched-negative 分数。
- 🟡 警告 FG-Caption-Detail：图注没有说明种子数，也没有定义粗体。
- 🟡 警告 图注一致性：一些值与 Table 10、12 和 14 中的相同单元格不同 (SBERT，100 个 matched 负样本)。WikiCS fused matched 在这里是 `0.618 / \textbf{0.560}`，其他地方是 0.563。CiteSeer text 是 `0.648 / 0.618`，对比 Table 10 中的 0.617。CiteSeer popularity matched 是 `0.132 / 0.064`，对比 Table 10 "Degree only" 中的 0.065。修复：使用同一次运行。

### tab10_gate_ablation.tex (Table 10，`table*`)

- 🟢 通过 FG-Table-Lines：`{llrrrrrrrrrrc}`。
- 🔵 信息 FG-Table-Spacing：自然宽度约 443 pt，所以 `\resizebox{\textwidth}` 将表格放大约 1.10× (≈8.8 pt)，高于其他全宽表格 (8 pt)。修复：去掉 `\resizebox`，使各表字号一致。默认行距。
- 🟡 警告 FG-Table-Width：表头 `Structure` 标记的是一列编码器名称 (`SIGReg-JEPA`、`Spectral-PPR`)，而 Table 1、6 和 8 用 "Structure" 表示仅结构分数。请改名为 "Encoder" 或 "Structural encoder"。表头右对齐。
- 🟢 通过 FG-Table-Bold：我检查了全部 21 个粗体单元格。每个都是其负样本集分组内该行的最佳值，并且并列 `\textbf{0.397} & \textbf{0.397}` (Cora SIGReg) 两边都加粗。
- 🟡 警告 FG-Caption-Detail：未定义粗体 ("best per row within each candidate set")。
- 🔴 不通过 图注/内容一致性："A fixed weight with a popularity prior beats the gate in 2 of 20" 与表格不符。有五个单元格中固定 $w$ + prior > gate：两个已点名的 (WikiCS 和 BookHis 的 Spectral-PPR，random)，加上 WikiCS Spectral-PPR matched (`0.601 & 0.599`)、BookHis SIGReg-JEPA matched (`0.496 & 0.493`) 和 BookHis Spectral-PPR matched (`0.521 & 0.518`)。同样，"adding the same prior to the gate beats it in 18 of 20 and ties in 2" 也不相符。表格显示 18 次胜、1 次精确并列 (Cora SIGReg random，0.397) 和 1 次负 (CiteSeer SIGReg random，`\textbf{0.483} & 0.481`)。这些计数大概是按 95% bootstrap 算的。修复：写 "significantly beats" 或 "ties (interval includes zero)"，并像 Table 13 那样用 $^{*}$ 标出显著的单元格。

### tab11_webkb_signed.tex (Table 11，单栏)

- 🟢 通过 FG-Table-Lines：`{lrrrrrr}`。`|` 字符只在 `$|\lambda|$` 中。
- 🟡 警告 FG-Table-Spacing：`\resizebox{\columnwidth}` 将表格缩放约 0.70，约 5.6 pt，主要因为 ± 单元格以及 `Largest $|\lambda|$, $P_S$ (signed, \method)` 之类的标签。修复：将标准差移入图注，或将该表移到 `table*`。
- 🟡 警告 FG-Table-Width：Fused 列 (`0.249 $\pm$ 0.073`) 比 Struct. 列 (`0.239`) 宽得多。
- 🔵 信息 FG-Table-Bold：没有粗体。这是允许的，不过对最佳行加粗会与其他表一致。
- 🟡 警告 FG-Caption-Detail：`--` (不适用) 和 $\lambda$ (邻接矩阵特征值) 未定义。图注声称 "does not raise ROC-AUC consistently"，但表中没有 ROC-AUC。请指出它在哪里展示，或删掉该论断。
- 🟡 警告 图注一致性：signed \method 行 (`0.306 $\pm$ 0.107 & 0.263 & 0.226 $\pm$ 0.072 & 0.195 & 0.322 $\pm$ 0.086 & 0.249`) 与 Table 2 中的同一配置 (fused 0.304, 0.232, 0.322) 以及 Table 5 (structure 0.263, 0.198, 0.255) 不同。
- 🟢 通过 图注论断：signed 在全部三个图上的 fused MRR 都优于 unsigned，且没有 $P_S$ 的幅值排序会造成损害。

### tab12_deal.tex (Table 12，`table*`)

- 🟢 通过 FG-Table-Lines：`{lrrrrrrrrrrrr}`。
- 🔵 信息 FG-Table-Spacing：默认行距，8 pt，无缩放，约 416 pt。
- 🟡 警告 FG-Table-Width：表头右对齐。
- 🟢 通过 FG-Table-Bold：我检查了全部 10 个粗体单元格。每个都是其候选组内该行的最佳值 (例如 WikiCS matched `\textbf{0.599}`，Spectral)。
- 🟡 警告 FG-Caption-Detail：未定义粗体。"The last two columns are \method's fused scores" 应写作 "the last two columns of each group"，因为两半都以 SIGReg 和 Spectral 结束。
- 🔴 不通过 图注/内容一致性：CiteSeer Spectral fused 在这里是 `0.478` (random) 和 `0.665` (matched)。Table 1、6 和 10 给出 random 为 0.483，Table 10 给出 matched 为 0.667，Table 14 给出 0.482。所有这些图注都声称拆分和候选集完全相同，所以至少有一个表的数字是错的。其他 Spectral 和 SIGReg 单元格与 Table 10 相符。

### tab13_gate_candidates.tex (Table 13，`table*`)

- 🟢 通过 FG-Table-Lines：`{llrrrrrrrrrc}`。
- 🔵 信息 FG-Table-Spacing：缩放使表格略微放大 (约 1.04×)。默认行距。
- 🟡 警告 FG-Table-Width：分组表头 `Gate $-$ (full ranking)` 读起来像 "gate minus full ranking"。请改名为 "Gate $-$ other rule (full ranking)"。表头 `Structure` 再次存放编码器名称 (见 tab10)。表头右对齐。
- 🟢 通过 FG-Table-Bold：没有粗体。显著性用 $^{*}$ 标记，图注对其作了定义。
- 🟢 通过 FG-Caption-Detail：候选集、逐度数 logistic 和 $^{*}$ 都已定义。"All 30 random, matched and full-ranking cases" 正确 (每个值都为正且带星)。精确度数候选集 "Ties in 7 of 10" 正确 (7 个没有星)。Full 的差值与左侧块在舍入范围内一致。
- 🔵 信息：`Exact-degree coverage` 只出现在每个数据集的第一行。请在图注中说 "per dataset"。

### tab14_leap.tex (Table 14，`table*`)

- 🟢 通过 FG-Table-Lines：`{lrrrrrrrrrrrrrr}`。
- 🔵 信息 FG-Table-Spacing：缩放约 1.03，约 8 pt。默认行距。
- 🟡 警告 FG-Table-Width：表头右对齐，且 `$^{+}$`/`$^{-}$` 上标使右对齐列中的数字错位。
- 🟢 通过 FG-Table-Bold：我检查了全部 10 个粗体单元格。每个都是其候选组内该行的最佳值。
- 🟢 通过 标记：每个 $^{+}$/$^{-}$ 相对于 LEAP + fixed $w$ 的方向都正确 (例如 `0.408$^{-}$` < 0.449，`0.576$^{+}$` > 0.554)。
- 🟡 警告 FG-Caption-Detail：未定义粗体。"The last two columns" 与 tab12 存在同样的问题。
- 🟡 警告 一致性：CiteSeer Spectral random 为 `0.482`，与 0.483 (Table 1、6、10) 和 0.478 (Table 12) 不一致。见 tab12。

### tab15_chrono_arxiv.tex (Table 15，单栏)

- 🟢 通过 FG-Table-Lines：`{lcccc}`。
- 🔵 信息 FG-Table-Spacing：8 pt，无缩放，在 234 pt 中约 217 pt。默认行距，这个较高的表格可能适合用 1.05。
- 🟢 通过 FG-Table-Width：列居中 (`c`)，表头为单个词，数字宽度相同。
- 🟢 通过 FG-Table-Bold：4 个粗体单元格中的每一个都是其列在全部 19 行中的最大值 (0.697, 0.665, 0.754, 0.120)。
- 🔵 信息 FG-Caption-Detail：未定义粗体 (每列最佳)。
- 🟡 警告 图注/内容一致性："We run the baselines with random and degree-matched candidates only" 与 two-tower 行不符，后者没有 matched 结果 (`Two-tower & 0.566 & -- & -- & --`)。修复："two-tower with random candidates only; DEAL and LEAP with random and matched"。`LEAP + gate$_{\text{wide}}$` 行使用的下标只在 Table 14 的图注中定义；在这里也请定义。`--` 未明确定义。

---

### 计数

- 🔴 不通过：4。tab4 字号 ≈5.2 pt；tab6 字号 ≈4.8 pt，括号内容 ≈3.6 pt；tab10 图注计数 "2 of 20" 和 "18 of 20 ... ties in 2" 与印出的数字不符；CiteSeer Spectral fused 在 tab12 中为 0.478，在 tab14 中为 0.482，在其他地方为 0.483。
- 🟡 警告：41
- 🟢 通过：42，包括对所有表格都通过的 3 项检查 (无竖线，图注按 ICML 要求置于上方，无粗体行或表头)
- 🔵 信息：19


## B14 — G.5 数值准确性(正文 vs. 表格)

来源:`paper/main.tex` + `paper/tables/*.tex`。下面每个数值都是根据表格单元格、使用四舍五入后的表格值手工计算得出的。"Gate − fixed" 等表示所印的三位小数值之差。

小结:🔴 5 · 🟡 22 · 🟢 ~95 · 🔵 ~35

---

### 摘要

- 🟢 `this degree gate beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives`:Tab10 中 Gate > Fixed w 在全部 20 个单元格中成立(最小差距 0.007)。
- 🟢 `and when each new node ranks all observed nodes`:Tab13 的 Full 列在全部 10 行中均带星号且为正。
- 🟢 `on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20`:Tab15 SIGReg gate − fixed = +0.057/+0.018/+0.006/+0.015,Spectral +0.037/+0.005/+0.002/+0.007。Spectral 在精确度数(exact-degree)上持平(正文 §4 这样说)。通过,但请注意摘要中的 "beats" 包含了持平的情形。
- 🟢 `Most of its gain comes from ranking existing nodes of different degrees against each other`:Tab13 的 Exact 列 10 行中只有 3 行带星号。
- 🟢 `the gate also improves a supervised two-tower model and DEAL over their best constant weight`:Tab6 中 Fused (degree) > Fused (fixed w) 在 7/7 行成立。Tab12 中 + gate > + fixed w 在数值上 10/10 个单元格成立(最小差距 +0.002 和 +0.003 正是正文所报告的持平情形)。
- 🟢 `but it does not help LEAP`:Tab14 有 2 胜、4 平、4 负。
- 🟢 `PGJ beats text cosine on all 16 configurations`:Tab1 有 16 个公开行,且两种融合变体在每一行都高于 text cosine。
- 🟢 `and LEAP on all five graphs`:Tab14 中每个单元格的 min(PGJ) − max(LEAP fusions) ≥ 0.011。
- 🟡 `trains 4 to 20 times faster than a tuned two-tower model on the three larger graphs`:Tab7 的 two-tower(最佳设置)/ Spectral-PPR 给出 PubMed 33.6/8.4 = 4.0,WikiCS 125.4/6.1 = **20.6**,BookHis 129.3/12.0 = 10.8。上限四舍五入为 21;请写成 "4 to 21" 或 "about 4 to 20"。
- 🟡 `Link-supervised structure scores higher there`:大体正确,但并非每个单元格都成立。Tab6 WikiCS LLM2Vec:Spectral-PPR fused **0.564** > two-tower fused (degree) 0.557。Tab12 WikiCS matched:Spectral **0.599** ≥ DEAL + gate 0.598。
- 🟡 `on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ`:它们击败的是**不带先验的门控 PGJ**(Tab15:0.658/0.603 random,0.629/0.622 matched)。PGJ gate + prior(0.689/0.697 random,0.665/0.661 matched)击败了 text + prior(0.675/0.634)、DEAL + gate(0.685/0.642)和 LEAP + fixed w(0.670/0.661;在 Spectral matched 上与 LEAP 的 0.661 持平)。请写成 "gated PGJ" 或 "PGJ without a popularity prior"。

### 引言

- 🟡 `(0.006 to 0.057 Mean Reciprocal Rank, MRR)`:Tab10 Gate − Fixed w,最小差距:PubMed matched 0.610−0.603 = 0.007 和 0.618−0.611 = 0.007,BookHis Spectral matched 0.518−0.511 = 0.007。最大:PubMed Spectral random 0.477−0.420 = 0.057。因此 Tab10 给出 0.007 到 0.057。Tab13 的 "Matched" 给出 BookHis Spectral 为 +0.006,所以两张表的舍入不同。请选定一个来源(§4 中的 `by 0.006 to 0.057 MRR` 也是如此)。
- 🔵 `it never loses to a constant weight plus an explicit popularity prior (6 wins, 4 ties`:Tab10 matched,Gate − (Fixed w + prior):Cora +0.020/+0.023,CiteSeer +0.027/+0.020,PubMed +0.004/+0.001,WikiCS +0.015/**−0.002**,BookHis **−0.003/−0.003**。门控在 3 个单元格中数值上较低,因此 "never loses" 取决于未展示的 bootstrap 区间。胜/平的划分是合理的(持平 = PubMed Spec、WikiCS Spec、BookHis ×2)。
- 🟢 `with candidates of one degree it mostly ties the constant weight`:Tab13 Exact,7/10 未带星号。
- 🟢 `on all seven configurations we test`:Tab6 有 7 行,全部 degree > fixed。
- 🔵 `for DEAL it beats the best constant weight in 8 of 10 graph and negative-set combinations and ties in 2`:Tab12 + gate − + fixed w = .037 .046 .049 .010 .015 / .032 .035 .008 **.002 .003**。一致;持平的判定需要置信区间。
- 🟢 `for LEAP ... it wins in only 2 of 10 and loses in 4`:Tab14 在 Cora/CiteSeer matched 上有 + 标记,在 PubMed/WikiCS/BookHis random 和 BookHis matched 上有 − 标记。
- 🟢 `\method beats text cosine on all 16 public TAG configurations, a supervised MLP and bad-view SSL on every row`:Tab1 中 max(fused) > Sup-MLP 且 > BadView 在全部 18 行成立。
- 🟢 `LEAP on every graph with or without text fusion`:见 §4 的 LEAP 检查。
- 🟡 `trains 4 to 20 times faster than the tuned two-tower on the three larger graphs`:与摘要相同(WikiCS 为 20.6×)。
- 🟢 `43 to 59 times faster than LEAP on all six graphs`:Tab7 LEAP/Spectral = 49.8、43.4、46.2、59.1、53.2、43.3。
- 🟡 `but popularity alone beats gated \method with random negatives`:Tab15 没有仅含流行度的行。0.675 那一行是 "Text + degree prior",所以这是文本加流行度,而不是单独的流行度。§4 的措辞是正确的(`Text cosine plus a $\log(1+d_u)$ prior alone scores 0.675`)。
- 🟢 `and LEAP and DEAL with text fusion beat it`:0.670/0.661 和 0.685/0.642,对比门控的 0.658/0.629(SIGReg)和 0.603/0.622(Spectral)。
- 🟡 `structure-only \method trails text cosine on every Cora and CiteSeer row`:Tab1 Cora Platonic-Wiki-BERT 的 structure 为 **0.131**(SIGReg)和 **0.115**(Spectral),均高于 text 的 0.103。请像 Tab1 的图注一样加上 "public"。
- 🟡 `with the same gate the two-tower model and DEAL score higher than \method on PubMed, WikiCS and BookHis`:并非每个单元格都成立。在 WikiCS LLM2Vec 上,Spectral-PPR fused 0.564 > two-tower 0.557(Tab6)。在 WikiCS matched 上,Spectral 0.599 对 DEAL + gate 0.598(Tab12)。
- 🟢 `overtakes text above roughly 4 to 16 of them, depending on the graph`:Tab8 的交叉点位于 4–7 区间(Cora、CiteSeer)、8–15(PubMed)和 16+(WikiCS)。
- 🟢 `With degree-matched negatives, fused scoring still beats text on all four graphs we test`:Tab9 matched fused 0.595/0.679/0.610/0.560 对 text 0.518/0.618/0.570/0.377。
- 🔵 `Pearson $r = 0.926$ across 60 configurations; $r = 0.812$ without the bad-view baseline`:仅有图,没有表。数量是一致的:20 个数据集–编码器对(18 个 Tab1 行 + CiteSeer 和 PubMed 上的 PWB)× 3 个结构编码器 = 60,不含 BadView 则为 40。
- 🟢 `lifts MRR by 39\% to 69\%`:Tab2 fused / earlier structure:0.304/0.217 = +40.1%,0.232/0.167 = +38.9%,0.322/0.191 = +68.6%。
- 🟢 `(19\% to 34\% when both use structure only)`:Tab5 PGJ / Tab2 earlier:0.263/0.217 = +21.2%,0.198/0.167 = +18.6%,0.255/0.191 = +33.5%。
- 🔵 `3.1\% paired anchors suffice to beat text cosine on WikiCS`:算术成立(256/(0.7·11,701) = 3.13%)。MRR 的说法仅有图。
- 🟡 `transfers zero-shot across disjoint graphs with up to 98.7\% retention`:Tab3 的 Ret. 显示 99%。根据所印的 MRR,0.409/0.413 = 99.0%,舍入所允许的区间为 [98.8%, 99.3%],因此 98.7% 不可能来自表中的均值。它可能是逐种子比值的平均;若是如此,请说明这一点,或改用 99%。G.5 也适用:§4 称之为负面结果(原始文本在全部六对上击败 Q_src),而引言则将其作为正面发现呈现。

### 方法 §3(正文中的数字)

- 🔵 `mean observed degree 25.1`:根据 Tab7,2·103,677/(0.7·11,701) = 25.3。接近;定义可能不同(例如按划分分别取均值)。
- 🔵 `mean degree 1.7 to 3.1`:根据 Tab7 并取 70% 的观察节点,Cora = 2.80,CiteSeer = 1.80,PubMed = 3.18(因此约为 1.8 到 3.2)。没有精确的观察节点数就无法确定。请核对定义。
- 🔵 `8\% to 20\% of observed nodes become isolated`:不在表中。

### §4.1 设置

- 🟡 `BookHis (41,551 nodes, 179,287 undirected edges)` 对比 Tab7 `41{,}551 / 124{,}490` 观察到的边:70% 的节点划分应保留约 0.7² ≈ 49% 的边。其他图保留 47–50%(Cora 2,654/5,278 = 0.50,CiteSeer 0.47,PubMed 0.50,WikiCS 0.48),但 BookHis 保留了 **69%**。可能是总边数或观察到的边数有误,或者边的计数方式不同。请核对。
- 🟢 同质性数值(0.196、0.131、0.108、0.380)与 Tab2 的标签(0.20、0.13、0.11、0.38)相符。
- 🟢 `On seven representative rows`:Tab6 有 7 行。

### §4.2 主要结果

- 🟢 `The better fused score beats text cosine, Sup-MLP-Link and BadView-SSL on every row`:Tab1,全部 18 行。
- 🟢 Tab1 图注 `each fused variant alone also beats text cosine on every row (smallest margin 0.045, CiteSeer SBERT)`:0.483 − 0.438 = 0.045 是全部 36 个融合单元格中的最小值。
- 🟡 Tab1 图注 `structure-only scores trail text cosine on every public Cora and CiteSeer row and on PubMed SBERT`:列表不完整。PubMed RoBERTa Spectral-PPR 的 structure **0.338** < text 0.377,同样落后。
- 🟡 `On dense WikiCS, structure alone already beats both text cosine and Sup-MLP-Link`:对 4 个公开行成立。在 WikiCS Platonic-Wiki-BERT 上,SIGReg structure 0.150 < Sup-MLP 0.208。请加上 "public" 或 "on every public row"。
- 🔵 `GraphSAGE-ColdStart collapses to 0.110 MRR on SBERT (and Text-kNN-Struct lags on sparse Cora at 0.289)`:不在任何表中。
- 🟢 `Fusion raises WikiCS LLM2Vec further to 0.564 MRR`:Tab1 Spectral fused 0.564。🔵 `(0.962 ROC-AUC)` 不在表中。
- 🟢 `WikiCS OpenAI emb-3 to 0.545 MRR`:Tab1 0.545。
- 🟢 `0.369 and 0.307 versus 0.461 on CiteSeer OpenAI emb-3`:Tab1。
- 🟢 `structure-only MRR on 14 of 16 rows`:SIGReg 仅在 WikiCS LLM2Vec(0.495 < 0.505)和 WikiCS OpenAI(0.497 < 0.498)上低于 Spectral。
- 🟢 `in fused MRR on 8 of 16 rows`:SIGReg ≥ Spectral 的有 Cora OpenAI 和 RoBERTa(持平 0.416)、CiteSeer ×4(RoBERTa 持平 0.496)、BookHis ×2,共 8 行。
- 🟢 `leads in structure-only MRR on all five PubMed and BookHis configurations`:0.402/0.350,0.391/0.338,0.362/0.313,0.401/0.397,0.361/0.352。
- 🟢 `0.511 versus 0.503 on RoBERTa, 0.461 versus 0.450 on SBERT`:Tab1。
- 🔵 `Mutual-10NN alignment drops to 0.074 to 0.168`:不在表中。
- 🟢 `fused scoring beats text cosine everywhere and beats Sup-MLP-Link on WikiCS and Cora`:PWB 行给出 0.304 > 0.208 和 0.165 > 0.156。
- 🔵 `(0.224 versus 0.218)`:来自扩展扫描,不在表中。
- 🟡 图 4 图注 `structure alone trails text cosine on the sparse citation graphs`:§3 把 PubMed 算作稀疏引文图,而在 PubMed 上,LLM2Vec 和 RoBERTa 的 SIGReg structure(0.402、0.391)击败了 text(0.314、0.377)。除非该子图的 PubMed 编码器是 SBERT,否则这只对 Cora 和 CiteSeer 成立。

### §4.3 跨结构得分的门控(双塔)

- 🟢 `The tuned tower beats every structure-only score, including dense WikiCS (0.440 versus 0.428 on SBERT, 0.516 versus 0.495 on LLM2Vec) and sparse CiteSeer (0.458 versus 0.310 on SBERT)`:Tab6 中 Alone > Structure 在 7/7 行成立,并且也高于 Tab1 的 Spectral structure。
- 🟢 `Degree-adaptive weighting helps the tower on every row (for example, 0.438 to 0.475 on WikiCS SBERT and 0.516 to 0.557 on WikiCS LLM2Vec)`:Tab6。
- 🟢 `PubMed (0.496 versus 0.472), both WikiCS rows (0.475 versus 0.456, 0.557 versus 0.522) and BookHis (0.484 versus 0.461)`:Tab6。
- 🟢 `on WikiCS it also has higher Hits@10 and ROC-AUC`:0.679/0.942 对 0.646/0.920,以及 0.758/0.967 对 0.710/0.945。
- 🟡 `stays ahead on Cora and CiteSeer by 0.005 to 0.014 MRR`:Tab6 给出 Cora 0.397 − 0.384 = **0.013**,CiteSeer SBERT 0.005,CiteSeer OpenAI 0.010。表中的最大值是 0.013。"Within 0.014"(Tab6 图注、图 4、局限性)仍然成立,但 "by … to 0.014" 没有所印数值的支持。
- 🔵 `which is within one to two seed standard deviations`:Tab6 中没有显示标准差。
- 🟢 `Fused Spectral-PPR has the best MRR on three of the seven rows (Cora, CiteSeer SBERT and WikiCS LLM2Vec)`:0.402、0.483(与 SIGReg 的 0.483 持平;两者均加粗)和 0.564。注意 CiteSeer 是持平。
- 🟢 `(by 0.019, 0.009 and 0.034)`:0.496−0.477,0.475−0.466,0.484−0.450。
- 🔵 交叉对照:Tab6 的 SIGReg 数值与 Tab1 不同(Cora structure 0.287 对 0.284,CiteSeer SBERT 0.310 对 0.322,fused 0.483 对 0.486,CiteSeer OpenAI fused 0.518 对 0.521,WikiCS SBERT fused 0.456 对 0.458)。图注解释了重新运行的情况,所以这不是错误,但与 Tab1 比较的正文应当使用匹配的数值。

### §4.3 度数门控是否必要?(Tab10)

- 🟢 `the gate rows reproduce Table~\ref{tab:main_results} to within 0.004 MRR`:最大差距是 Cora SIGReg,0.401 − 0.397 = 0.004。
- 🟡 `by 0.006 to 0.057 MRR`:Tab10 给出 0.007 到 0.057(见引言条目)。
- 🔵 `the 95\% paired bootstrap interval over test edges excludes zero in all 20 cases`:未展示置信区间。
- 🟢 `it beats the gate for Spectral-PPR on the two densest graphs, WikiCS and BookHis (by 0.031 and 0.027 MRR)`:0.497 − 0.466 = 0.031 和 0.477 − 0.450 = 0.027。这是仅有的 2 个 random 单元格中 fixed + prior > gate 的情形(图注 `2 of 20` ✓)。
- 🟢 `where ranking by degree alone reaches only 0.043 to 0.095 MRR`:Tab10 matched 仅度数的数值为 0.095、0.065、0.043、0.052、0.048。
- 🔵 `(6 wins and 4 ties for the gate)`:见引言条目;4 个 "持平" 中有 3 个门控在数值上较低。
- 🔵 `the gate beats the fixed weight in 18 of 20 cases and ties in 2`:Gate + prior > Fixed + prior 在数值上于全部 20 个单元格成立。最小差距为 WikiCS SIGReg random(+0.004)和 WikiCS Spectral matched(+0.001),它们是合理的持平情形。需要置信区间。
- 🟢 `Spectral-PPR on WikiCS rises from 0.466 to 0.506` 和 `(0.599 to 0.602)`:Tab10。
- 🔵 `69.3 versus 93.3 on WikiCS`:不在表中。

### §4.3 门控的收益来自何处(Tab13)

- 🟢 图注 `beats a fixed weight in all 30 random, matched and full-ranking cases`:全部 30 个单元格均带星号且为正。
- 🟢 `on all ten graph and encoder pairs (by 0.010 to 0.061 MRR)`:Full 列最小值为 +0.010(BookHis SIGReg),最大值为 +0.061(WikiCS Spectral)。左侧子图的差值在 ±0.001 内一致。
- 🟢 `a fixed weight barely moves MRR from text cosine on Cora, CiteSeer and BookHis ($-0.004$ to $+0.007$)`:fixed − text = −0.004、+0.003、−0.004、−0.001、+0.007、−0.001。
- 🔵 `never more than 0.3 percentage points above ... (for example, 2.1\% versus 8.9\% on Cora and 85.9\% versus 85.6\% on WikiCS)`:不在表中。示例的算术成立(85.9 − 85.6 = 0.3)。
- 🟢 `it ties a fixed weight in 7 of 10 cases. It wins only on WikiCS, where just 12\% ... and for Spectral-PPR on BookHis`:Exact 带星号的 = WikiCS ×2 和 BookHis Spectral;覆盖率为 12%。
- 🔵 `rises only from between 0.21 and 0.46 at degree 1 to between 0.40 and 0.57 ... from between 0.05 and 0.11 to between 0.71 and 0.90`:不在表中。
- 🟢 `the gate is ahead in 7 of 10 cases and behind in 1`:Per-degree logistic 带星号为 + 的 = Cora Spec、CiteSeer ×2、WikiCS ×2、BookHis ×2(7 个);带星号为 − 的 = PubMed Spec(1 个)。
- 🟢 `ties the gate on BookHis and for Spectral-PPR on PubMed, and beats it for Spectral-PPR on WikiCS (by 0.007)`:Fixed w + prior 列:+0.002、−0.004、−0.002 未带星号;−0.007*。

### §4.3 DEAL(Tab12)

- 🟡 `(by 0.013 to 0.031 MRR; Spectral-PPR ties it on CiteSeer)`:PGJ − DEAL(random):Cora 0.026/0.031,PubMed 0.017/0.022,CiteSeer SIGReg 0.483 − 0.471 = **0.012**。表中给出 0.012 到 0.031。
- 🟡 `loses on the two densest graphs, WikiCS and BookHis (by 0.016 to 0.046)`:WikiCS 0.026/0.016,BookHis 0.495 − 0.461 = 0.034 和 0.495 − 0.450 = **0.045**。表中给出 0.016 到 0.045。
- 🟢 `with degree-matched negatives it also loses on PubMed, and only Spectral-PPR on WikiCS ties DEAL`:PubMed 0.610/0.618 < 0.630。WikiCS Spectral 0.599 对 0.594(+0.005,按置信区间为持平);其余每个 matched 单元格都是明确的胜或负。
- 🟢 `improves on DEAL's own score on every graph under both kinds of negatives (by 0.004 to 0.056)`:gate − DEAL = .035 .033 .056 .010 .020 / .039 .047 .016 .004 .007。
- 🟢 `changes DEAL's MRR by only $-0.013$ to $+0.012$`:fixed − DEAL = −.002 −.013 +.007 .000 +.005 / +.007 +.012 +.008 +.002 +.004。
- 🟢 `beats that constant weight in 8 of 10 cases (by up to 0.049)`:最大值是 PubMed random 0.511 − 0.462 = 0.049。🔵 持平情形(+0.002、+0.003)需要置信区间。
- 🔵 `DEAL with the gate beats both \method variants in 17 of 20 ... and ties in the other 3`:DEAL + gate − PGJ 在 20 个单元格中有 19 个为正(WikiCS matched Spectral 为 −0.001)。最小差距为 Cora random Spec +0.004、Cora matched SIGReg +0.003 和 WikiCS matched Spec −0.001,它们是合理的持平情形。需要置信区间。
- 🟡 交叉对照:CiteSeer Spectral random 在 Tab12 中为 **0.478**,而在 Tab1 和 Tab10 中为 0.483,在 Tab14 中为 0.482;CiteSeer Spectral matched 在 Tab12 中为 0.665,而在 Tab10 和 Tab14 中为 0.667。图注称划分和候选集相同,因此同一个 PGJ 单元格应当一致。

### §4.3 LEAP(Tab14)

- 🟢 `LEAP scores below text cosine on Cora, CiteSeer and PubMed under both kinds of negatives, above it on WikiCS, and on BookHis above it only with random negatives`:全部 10 个单元格均核对无误。
- 🟢 `both \method variants beat it on every graph (by 0.10 to 0.33 MRR`:PGJ − LEAP,最小值 WikiCS SIGReg random 0.456 − 0.357 = 0.099,最大值 CiteSeer SIGReg matched 0.679 − 0.347 = 0.332。
- 🟢 `helps it on every graph (by 0.04 to 0.28)`:fixed w − LEAP = .154 .272 .132 .041 .103 / .132 .282 .140 .044 .105。
- 🟢 `still score higher than every LEAP fusion on every graph (by 0.011 to 0.086)`:最小值 PubMed SIGReg matched 0.610 − 0.599 = 0.011,最大值 WikiCS Spectral matched 0.599 − 0.513 = 0.086。
- 🟢 `wins in 2 of 10 ..., ties in 4 and loses in 4`:来自 +/− 标记。
- 🟡 `by 0.015 to 0.047: with random negatives on PubMed, WikiCS and BookHis, and with degree-matched negatives on BookHis`:各项损失为 0.449−0.408 = 0.041、0.398−0.369 = 0.029、0.438−0.391 = 0.047、0.476−0.462 = **0.014**。表中给出 0.014 到 0.047。
- 🟢 `extending the grid to 500 gives 4 wins, 2 ties and 4 losses, with the same four losses`:gate_wide 标记在 Cora、CiteSeer、PubMed 和 WikiCS matched 上为 +,在 PubMed、WikiCS 和 BookHis random 以及 BookHis matched 上为 −。
- 🔵 `Its selected $\tau_0$ is 20 ... on every split`:不在表中。

### §4.3 按时间顺序划分的 arXiv(Tab15)

- 🔵 `($-0.003$ for SIGReg-JEPA, $-0.020$ for Spectral-PPR)`(窄网格):不在 Tab15 中。
- 🟡 `($+0.058$ random, $+0.018$ matched, $+0.006$ exact-degree, $+0.015$ full ranking)`:Tab15 给出 0.658 − 0.601 = **0.057**;matched 0.018 ✓,exact 0.006 ✓,full 0.015 ✓。这只是舍入问题,但表中给出的是 0.057。
- 🔵 `for Spectral-PPR under three, tying with exact-degree`:+0.037、+0.005、+0.002(持平)、+0.007。把 +0.005 称为胜出需要置信区间。
- 🟢 `0.675 with random negatives, above both gated \method variants (0.658 and 0.603)`。
- 🟢 `a constant weight plus the prior beats the gate on every candidate set but exact-degree`:SIGReg 0.685 > 0.658,0.649 > 0.629,0.120 > 0.105(exact 0.754 对 0.753 为持平);Spectral 0.688 > 0.603,0.652 > 0.622,0.119 > 0.088(exact 0.750 = 0.750)。
- 🟢 `(0.689 and 0.697 random, 0.665 and 0.661 matched)` 和 `(by 0.016 and 0.009)`:0.665 − 0.649 和 0.661 − 0.652。`but not under full ranking`:0.109 < 0.120 和 0.114 < 0.119 ✓。
- 🟢 `LEAP ... (0.670 random, 0.661 matched) and DEAL with the gate (0.685, 0.642) both beat gated \method under both candidate sets`。
- 🟡 `though not \method with the gate and the prior`:Spectral gate + prior matched 为 0.661,恰好等于 LEAP + fixed w(0.661),而 SIGReg gate + prior random 为 0.689,对 DEAL + gate 0.685(+0.004)。请写成 "matches or beats"。
- 🟢 `helps DEAL ($+0.055$ random, $+0.014$ matched over a constant weight)`:0.685 − 0.630 和 0.642 − 0.628。
- 🟢 `(0.584 versus 0.586)`:Tab15 two-tower。
- 🟢 图注中的节点和边数(369,033 条边)与 Tab7 相符。🔵 `90{,}941 nodes`、`48{,}603`、`53\%`、`selected: 50 on every seed` 和 `at most 0.011` 无法从表中核对。

### §4.3 训练成本(Tab7)

- 🟢 `which has 39 to 52 times more observed edges`:103,677/2,654 = 39.1 和 103,677/2,002 = 51.8。
- 🟢 `takes 125\,s`(125.4)、`(13.0\,s)`、`(6.1\,s)`。
- 🟢 `34\,s and 129\,s, against 8.4\,s and 12.0\,s ... 26\,s and 91\,s`:33.6、129.3、26.2、90.7。
- 🟢 `takes 114 to 494\,s on the three larger graphs`:113.7、494.4、464.9。
- 🟢 `(3.72M on BookHis versus 0.53M for the tower)`:525K。
- 🟢 `comes within 0.009 MRR of the degree-fused tower or exceeds it`:Tab6 WikiCS SBERT 0.475 − 0.466 = 0.009;LLM2Vec 0.564 > 0.557。
- 🟢 `about 20 times less training time ... (80 times less than its full search)`:20.6× 和 494.4/6.1 = 81.0×。
- 🟢 `4 and 11 times faster but trails the fused tower by 0.019 and 0.034 MRR`:4.0×、10.8×;Tab6 0.496 − 0.477 和 0.484 − 0.450。
- 🟢 `trains in 6 to 58\,s on the five graphs`:5.9 到 58.1。
- 🟢 `1.4 to 6.1 times as long as Spectral-PPR`:2.81、3.79、1.42、6.15、4.84。
- 🟢 `less than the tower on the three larger graphs`:11.9 < 33.6,37.5 < 125.4,58.1 < 129.3。
- 🟢 `3{,}925 to 10{,}000 epochs`:Tab7 的 epoch 行,最小值 CiteSeer 3,925。
- 🟢 `takes 83 to 639\,s`(82.5 到 638.9;五个图)。
- 🟢 `43 to 59 times as long as Spectral-PPR on every graph`:43.3 到 59.1,包含 arXiv。
- 🟢 `Spectral-PPR takes 39\,s, against 70\,s ..., 190\,s ... and 1{,}684\,s`:38.9、69.9、190.4、1684.0。
- 🟢 `SIGReg-JEPA takes 297\,s there, longer than the tower or DEAL, and stores 11.6M parameters`:296.5、11.64M。

### §4.4 度数细分(Tab8、Tab9)

- 🟢 `(MRR at most 0.019 ...)`:d_u = 0 的 structure 数值为 0.010、0.007、0.019、0.006。
- 🟢 `overtaking text cosine at about 4 observed edges on Cora and CiteSeer, 8 on PubMed and 16 on WikiCS`(图注中也有):Cora 0.381 > 0.335(4–7);CiteSeer 0.454 > 0.345(4–7);PubMed 0.491 > 0.367(8–15);WikiCS 0.496 > 0.228(16+)。
- 🟢 `weakest on hubs (0.109 on Cora at $d_u \geq 16$)`:16+ 区间在每个图上都是最低的 text 值。
- 🟢 `60\% of Cora and 70\% of CiteSeer test edges have $d_u \leq 3$, ... 86\% of WikiCS`:10+17+33 = 60,21+22+27 = 70,86。
- 🟢 `fused scoring trails text cosine in the low-degree buckets of every graph`。
- 🔴 `by up to 0.11 MRR on WikiCS ($d_u$ from 8 to 15: 0.133 versus 0.245)`:0.245 − 0.133 = 0.112,但 Tab8 中 WikiCS 最大的差距出现在 **d_u = 0:0.377 − 0.259 = 0.118**。"Up to 0.11" 低估了最大值,并且所指的区间不是最大的那个。请写成 "by up to 0.12 (d_u = 0: 0.259 versus 0.377)",或写成 "0.11 at d_u 8–15"。
- 🔴 `(for example, 0.139 to 0.225 MRR for WikiCS edges with $d_u$ from 8 to 15)`:Tab8 给出 fused WikiCS 8–15 = **0.133**,而不是 0.139,而且正文称该实验使用相同的划分、SBERT 和 SIGReg-JEPA。请将基线与 Tab8 对齐,或说明这是不同的一次运行。
- 🔵 `overall MRR falls on all four graphs under random negatives (by 0.021 to 0.058)` 和 `$-0.019$ to $+0.014$ ... $-0.010$ to $+0.023$`:不在表中。
- 🟢 `(ranking by degree falls to 0.043 to 0.095 MRR)`:Tab9 matched 流行度数值为 0.095、0.064、0.043、0.052。
- 🔵 `except two small WikiCS buckets ($d_u = 1$ and 2 to 3, by at most 0.004)`:没有按区间划分的 matched 表。
- 🟢 `it stays above text overall on all four graphs` / Tab9 图注 `fused scoring stays above text on every graph`:对 random 和 matched 均成立。
- 🟢 `structure alone falls from 0.522 to 0.409 overall`。🔵 `(0.527 versus 0.569)` 不在表中。🟢 `(0.512 versus 0.377)`。
- 🔵 `ranking by degree still reaches 0.689 and 0.835 MRR there`:不在表中。
- 🟡 交叉对照:Tab9 WikiCS matched fused 为 **0.560**,但 Tab10 Gate(SIGReg matched)和 Tab12 SIGReg matched 都给出 0.563。Tab9 CiteSeer matched 流行度和 text 为 0.064/0.618,而 Tab10 为 0.065/0.617。相同设置,数值不同。
- 🟡 交叉对照:Tab8 称其使用 Tab1 的划分,但其 PubMed Overall 给出 structure **0.352** 和 fused **0.455**,而 Tab1/Tab6 PubMed SBERT 为 0.362 和 0.472(差 0.017)。CiteSeer structure 为 0.313 对 0.322。如果 Tab8 是较早的一次运行,请予说明。

### §4.5 编码器选择

- 🔵 r/ρ 数值(0.926、0.846、0.812、0.601、0.985、0.991、0.819、−0.175、0.065)仅来自图。
- 🟢 `which contribute only three and two text encoders`:Tab1 有 3 个 PubMed 和 2 个 BookHis 的公开编码器。
- 🔵 `(10 of 10 cases)`:5 个图 × 2 个良好视图编码器 = 10,是一致的;无法验证。

### §4.6 视图控制(Tab4)

- 🟢 `outperforms anonymous BadView-SSL by 2.9 to 13.1$\times$`:Tab1 SIGReg structure / BadView,最小值 BookHis SBERT 0.361/0.125 = 2.89,最大值 Cora OpenAI 0.353/0.027 = 13.07。
- 🔴 `reproduces the full SIGReg-JEPA trainer (0.254 versus 0.255 MRR on Cora, 0.291 versus 0.299 on WikiCS)`:Tab1 SIGReg(structure)SBERT 在 Cora 上是 **0.284**,在 WikiCS 上是 **0.432**(Tab6:0.287 和 0.428)。0.255 等于 Tab1 的 Spectral-PPR Cora SBERT structure 和 Tab5 的 Cora 条目,而 0.299 未出现在任何表中。如果所指的是另一次运行(例如不同的对齐器),请注明。按现在的写法,读者与 Tab1 对照时会看到 480 步的对照实验在 WikiCS 上远低于完整的 SIGReg-JEPA(0.291 对 0.432)。
- 🟢 `(at most 0.039 MRR on Cora and 0.067 on WikiCS)`:AnonGCN 各行。
- 🟢 `raises bad-view MRR to 0.213 on Cora and 0.292 on WikiCS`。
- 🟢 `good views score 0.200 versus 0.213 on Cora and 0.303 versus 0.292 on WikiCS`。🔵 `varied by about 0.01 MRR` 无法核对。
- 🟢 `leads EmbGCN + BadView by 1.2$\times$ on Cora (0.254 versus 0.213)`:1.19×。`ties it on WikiCS (0.291 versus 0.292)`、`(0.303)` ✓。
- 🟢 `(0.126 on Cora, 0.038 on WikiCS)`。
- 🔵 `(with std 0.5, ... 0.275 versus 0.221)`:不在表中。

### §4.7 锚点扩展

- 🟢 `256 paired anchors (3.1\% of observed nodes)`:256/(0.7 × 11,701) = 3.13%。
- 🔵 `0.70 to 0.75`、`up to 4$\times$ higher Hits@10`:仅有图。

### §4.8 异配图(Tab2、Tab5、Tab11)

- 🟢 `collapses Cornell ROC-AUC to 0.615`、`recovering Cornell ROC-AUC to 0.819 (0.835 for symmetric neural bilevel)`:Tab2。
- 🟢 `lifts five-seed MRR by 39\% to 69\% ... (reaching 0.304 on Wisconsin, 0.232 on Cornell, and 0.322 on Texas)`:+40.1%、+38.9%、+68.6%。
- 🟢 `improves over the earlier one by 19\% to 34\% (0.263, 0.198, and 0.255`:+21.2%、+18.6%、+33.5%。
- 🟢 `from 0.249 to 0.306 on Wisconsin, 0.189 to 0.226 on Cornell, and 0.187 to 0.322 on Texas`:Tab11。
- 🟡 交叉对照:同一个 signed P_S + fused 配置在 Tab2 中为 0.304/0.232/0.322,但在 Tab11 中为 **0.306/0.226**/0.322。Structure-only 在 Tab5 中为 0.263/0.198/0.255,在 Tab11 中为 0.263/**0.195/0.249**。该段落连续引用了两组数值。ROC 也不一致:Tab2 Cornell 为 0.819,而正文为 `0.855 versus 0.820`。
- 🔵 `in 11 of 15 seed-level comparisons`、`0.855 versus 0.820`:不在表中。
- 🟢 `Keeping magnitude modes without $P_S$ is the worst variant on every graph`:Tab11 fused 的 0.166、0.130 和 0.115 是四个变体中最低的。
- 🔴 `raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)`:Tab5 Amazon 的 "Unwhitened Stiefel" 是 **0.169**,由此得到 0.241/0.169 = +42.6%。只有 0.167 才给出 44.3%。要么表有误,要么正文有误。
- 🟢 `(0.815 structure-only versus 0.814 for manual whitening with fusion)`、`0.275 fused MRR (versus 0.293 ...)`:Tab2。
- 🟢 Tab2 图注中的数字(39–69%、19–34%、0.615/0.819/0.835、ROC 匹配)✓。
- 🟢 Tab5 图注 `(0.181 vs.\ 0.241)` 和 `best on three of six benchmarks and within 0.011 of the best on the other three`:Wisconsin 0.001,Cornell 0.011,Amazon 0.004。
- 🟢 Tab11 图注 `raises mean fused MRR over the unsigned encoder on all three graphs`。

### §4.9 跨图迁移(Tab3)

- 🟢 `$Q_{\mathrm{src}}$ keeps 76\% to 99\%`:Ret. 列。
- 🟡 `Raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs (by 0.049 to 0.107 MRR)`:raw − Q_src = 0.057、0.049、0.096、0.053、**0.106**、0.071。表中最大值为 0.106。
- 🟡 `and $Q_{\mathrm{tgt}}$ on five (by 0.031 to 0.053`:raw − Q_tgt = 0.053、0.035、0.034、**0.030**(OpenAI Cora→CiteSeer 0.470 − 0.440)、0.045。表中最小值为 0.030。🟢 `it trails by 0.002 from Cora to WikiCS`:0.224 对 0.226;居中后的 0.231 领先 ✓。
- 🟡 `below them by 0.038 from WikiCS to Cora with SBERT`:0.298 − 0.337 = **−0.039**。🟢 `within 0.003 ... on four pairs`(0.001、0.003、0.002、0.000)和 `above them by 0.016 with OpenAI emb-3`(0.338 − 0.322)✓。
- 🟢 `$Q_{\mathrm{tgt}}$ beats target-text PCA on only two pairs`:Cora→WikiCS(0.226 > 0.215)和 Cora→CiteSeer OpenAI(0.440 > 0.415)。
- 🟡 Tab3 图注 `Text cosine, raw or centered, beats both structure-fitted maps on every pair`:在 Cora→WikiCS 上,raw text 0.224 < Q_tgt 0.226,因此只有居中后的 text 在每一对上都击败两个映射。请改写,例如 "the better of raw and centered text cosine"。

### 附录 C(Tab5)

- 🔴 `Table~\ref{tab:alignment_ablation} compares five alignment regularizers`:Tab5 只有**四**行(Unwhitened Stiefel、AutoShrink、GCV-Ridge、GCV-Ridge-Polar)。
- 🟢 `degrades WebKB MRR below unwhitened Stiefel`:0.225 < 0.240,0.160 < 0.184,0.223 < 0.242。
- 🟢 `(0.181 versus 0.241)`、`best on three of six benchmarks (Texas, Cora, WikiCS) and within 0.011 of the best on the rest; unprojected GCV-Ridge leads on Wisconsin and Cornell, and hard PCA leads on Amazon-ratings`。
- 🟢 `$+0.141$ ... (0.261 to 0.402 on LLM2Vec, 54.0\% relative)`:0.402 − 0.261 = 0.141 且 0.402/0.261 = 1.540。0.402 与 Tab1 相符;🔵 0.261(较早的流程)不在表中。
- 🟢 `from 0.542 to 0.564 on WikiCS LLM2Vec and from 0.504 to 0.545 on WikiCS OpenAI emb-3`:终值与 Tab1 Spectral fused 相符;🔵 起始值不在表中。
- 🔵 `(64 of 64 comparisons)`:16 × 2 个编码器 × 2(structure、fused)= 64,是一致的;无法验证。🔵 `$+0.077$ to $+0.081$ on BookHis`,以及 Hits@10 数值 0.645→0.783 和 0.606→0.739,不在表中。

### 结论

- 🟢 `improves on text alone across five text-attributed graphs`。
- 🟢 `the gate beats the best constant weight on every graph, and its gain survives degree-matched negatives and full ranking`:Tab10 和 Tab13。
- 🟢 `does the same for DEAL on every graph with random negatives`:Tab12 + gate − + fixed w random = +0.037 到 +0.049,最小值 +0.010。
- 🟡 `popularity and link-trained baselines fused with text score higher than \method`:仅对不带先验的 PGJ 成立(见摘要条目)。
- 🟡 `link-supervised structure scores higher than our label-free \method on the larger graphs`:存在例外(Tab6 WikiCS LLM2Vec,Spectral 0.564 > 0.557;Tab12 WikiCS matched,Spectral 0.599 ≥ DEAL + gate 0.598)。
- 🟢 `Spectral-PPR offers most of the benefit at a fraction of the training cost`:Spectral 相对 text 的增益占双塔增益的比例:PubMed 0.095/0.114 = 83%,WikiCS SBERT 0.233/0.242 = 96%,BookHis 0.136/0.170 = 80%。时间少 4–21 倍。
- 🔵 Roman-empire `(0.527 ROC-AUC; fused scoring reaches 0.057 MRR versus 0.054 text cosine)`:不在表中。
- 🟢 `ties our encoder on WikiCS and trails it by 1.2$\times$ on Cora`:Tab4 0.292 对 0.291,以及 0.254/0.213 = 1.19。

### 相关工作(数字)

- 🟡 `it comes within 0.014 MRR of our fused structural scores on Cora and CiteSeer and beats them on PubMed, WikiCS and BookHis`:"our fused structural scores" 包含 Spectral-PPR。Tab6 Cora 双塔 0.384 对 Spectral **0.402**,差距 0.018 > 0.014,并且 WikiCS LLM2Vec Spectral 0.564 > 双塔 0.557。该说法仅对 SIGReg-JEPA 成立,其他章节也是如此表述的。
- 🟢 `our degree gate improves DEAL over its best constant weight on every graph with random negatives` 和 `\method beats it on every graph, with or without text fusion`(LEAP)。
- 🟡 `on its own it trails text cosine on sparse citation graphs`:在 PubMed(按 §3 属于稀疏引文图)上,SIGReg structure 对 LLM2Vec(0.402 对 0.314)和 RoBERTa(0.391 对 0.377)均优于 text。请写成 "on Cora and CiteSeer"。🟢 `and a supervised text tower on every graph we test`:Tab6 中 Alone > Structure 在 7/7 行成立。

### 局限性

- 🟢 `comes within 0.014 MRR of fused SIGReg-JEPA on Cora and CiteSeer and beats it on PubMed, WikiCS and BookHis`。
- 🟢/🔵 `DEAL with the gate beats both \method variants or ties them on every graph`:数值上 ≥ 的有 19/20 个单元格,一个为 −0.001;与 "ties" 一致。
- 🟡 `it loses to a constant weight about as often as it wins`:在主网格下是 2 胜对 4 负(Tab14),负的次数是胜的两倍;只有宽网格才给出 4/4。请写成 "more often than it wins",或引用宽网格。
- 🟢 `gated \method trails a text-plus-popularity score with random negatives and trails LEAP and DEAL with text fusion`:正确地限定为 "gated"。
- 🟢 `With random negatives this costs MRR on low-degree endpoints of every graph`:Tab8。

### 带数字的图注

- 🟢 图 1(概览图)`beats a constant mixing weight on every graph we test`:对五个图以及使用宽网格的 arXiv 成立。🔵 在 arXiv 上,若使用 τ0 ≤ 20 的网格则不成立(−0.003/−0.020,仅见于正文)。
- 🟢 图 4(b)`comes within 0.014 MRR ... on the three Cora and CiteSeer configurations and beats it on PubMed, both WikiCS configurations and BookHis`。
- 🔵 图 2、图 3 和图 1 对齐部分的数字(285 个世界、0.999、0.135、0.393、0.499、0.685、0.711、0.042、0.835、r/ρ):合成数据或仅有图。


# 第 4 阶段：逐节审查

## 第 4 阶段章节评审：标题与摘要

对照完整的 `paper/main.tex` 和 `paper/tables/*.tex`（截至 2026-12-21）进行评审。摘要源文共 246 词，单栏约 14 至 16 行（指南 S.3 上限：18）。

### 弱点（按重要性排序）

#### 1. "Link-supervised structure scores higher there" 把 PGJ 输给监督方法的范围说得比论文所示更小
摘要：*"Link-supervised structure scores higher there"*，其中 "there" 指回 *"the three larger graphs"*。
- **带门控的 DEAL 在小图上同样优于 PGJ。** 表 `tab:deal`（随机负样本）：Cora 0.406 对 0.397/0.402，CiteSeer 0.504 对 0.483/0.478。匹配负样本：CiteSeer 0.696 对 0.679/0.665。正文写道 *"DEAL with the gate beats both \method variants in 17 of 20 ... and ties in the other 3"*，局限性部分写道 DEAL+gate *"beats both \method variants or ties them on every graph"*。因此，链接监督的结构信号**在所有图上**至少与之相当，而不仅限于较大的图。只有双塔模型的比较仅限于较大的图。
- **即便在较大图的各行中，这一说法也并非处处成立。** 在表 `tab:two_tower` 中，融合后的 Spectral-PPR 在 WikiCS LLM2Vec 上 MRR 最佳（0.564，双塔为 0.557）。使用度匹配负样本时，Spectral-PPR 在 WikiCS 上与 DEAL+gate 持平或更优（0.599 对 0.598）。
- 审稿人若核对表 `tab:deal`，会认为摘要低估了最强基线。建议措辞："with the same gate, link-trained DEAL matches or beats PGJ on every graph, and a two-tower model beats it on the three larger ones."

#### 2. 速度声明选了最慢的强基线，并且遗漏了 arXiv
摘要：*"its training-free spectral variant trains 4 to 20 times faster than a tuned two-tower model on the three larger graphs"*。
- 数字是对的（表 `tab:cost`：33.6/8.4 = 4.0，129.3/12.0 = 10.8，125.4/6.1 = 20.6）。但 DEAL 在门控下比 PGJ 更强（见第 1 点），其耗时仅为 Spectral-PPR 的 1.4 至 6.1 倍。只与双塔模型比较，会使成本优势看起来比对最佳竞争者时更大。
- "The three larger graphs" 漏掉了 arXiv，即论文中最大的图。在该图上，Spectral-PPR 仅比双塔快 1.8 倍（38.9 秒对 69.9 秒），而 SIGReg-JEPA 比双塔和 DEAL 还要*慢*（296.5 秒）。正文对此说得很明白（*"label-free training as such is not cheaper than link-supervised training on the largest graph"*），摘要却没有。
- 措辞：*"training-free ... variant trains ... faster"* 自相矛盾。应改为 "runs" 或 "needs 4 to 20 times less compute"。
- "tuned two-tower" 可能被理解为包含 8 种设置的搜索。实际比值只使用双塔所选定的那一个设置，这才是公平的比较。应写成 "the selected setting of a tuned two-tower model"，或去掉 "tuned"。

#### 3. arXiv 门控结果依赖于一个在负面结果之后被放宽的网格，而摘要用一个简短的从句把这一点藏了起来
摘要：*"and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20"*。
- 在正文（`Chronological arrival on ogbn-arxiv`）中，验证集选出的 $\tau_0=20$ 位于网格的上边界。此后门控 *"does not beat a constant weight with degree-matched negatives ($-0.003$ ... $-0.020$), so here we widen the grid to 500"*。审稿人会问，放宽网格是否是对测试结果的反应。这是可以辩护的，因为验证集上选到边界本身就是一个信号，但摘要不应把它当作普通条件。应写成 "once the $\tau_0$ grid is widened beyond its default"，并在正文中说明触发放宽的正是验证集触及边界这一事实。
- 局外读者无法理解 "once $\tau_0$ may exceed 20"，因为默认网格尚未介绍。arXiv 上的基线没有获得宽网格（据 `tab:chrono` 的图注，DEAL 的门控在每个随机种子上都选了 20），因此跨方法的门控比较也并不对等。
- 在 arXiv 的精确度数候选集上，Spectral-PPR 与常数权重持平。这与 "most of its gain comes from cross-degree ranking" 并不矛盾，但摘要中的 "beats" 涵盖了两种编码器下的所有候选集。

#### 4. 摘要把 PGJ 的映射方向说反了，并且说它的映射是正交的
摘要：*"we map topology-only embeddings into text space with one closed-form orthogonal map (PGJ)"*。
- 在方法部分，$W_\lambda$ 是以文本回归结构，而 $\hat s_v = \mathrm{normalize}(Q\,\mathrm{normalize}(f_T(x_v)-m_T))$ 是把**文本映射到结构空间**（$Q$ 为 $k\times d$）。图 1 的图注同样写道 $Q$ *"maps the new node's frozen text embedding $t_v$ into the same space"*。摘要说的恰好相反。
- $Q$ 是行正交归一的（$QQ^\top=I_k$），论文自己也指出它 *"not [an isometry] on the full text space"*。"Orthogonal" 并不严谨。"Row-orthonormal" 或 "an orthogonal projection" 才准确。
- 摘要中从未展开 PGJ 这一缩写，而在正文中它代表 "Platonic Graph Alignment"，与字母对不上（J = JEPA 是早期名称的遗留）。要么改名使之吻合，要么在正文中展开缩写使其与字母相符。

#### 5. 摘要丢掉了正文保留的一些条件
- **编码器。** *"this degree gate beats the best constant mixing weight on five text-attributed graphs"* 来自表 `tab:gate_ablation`/`tab:gate_candidates`，二者**只使用 SBERT**。应加上 "(SBERT)"，或 "with one text encoder"。
- **流行度。** 在随机负样本下，对 Spectral-PPR 而言，常数权重加 $\log(1+d)$ 先验在 WikiCS 和 BookHis 上优于门控（表 `tab:gate_ablation`）。"Also with degree-matched negatives" 只对本来就知道匹配负样本为何重要的读者才算交代了这一点。加一个从句即可回答审稿人最可能提出的问题"门控是不是只是流行度？"："and it is not explained by a popularity prior once negatives are degree-matched"。
- **理论。** *"We also bound cold-start score error by cross-modal misalignment"* 漏掉了 *"against a structural oracle"*。第 2 节强调这 *"is not a ranking guarantee"*。摘要读者会以为它界定了所测量的链接预测误差（MRR）。应写成 "bound the error of the cold-start score against a structural oracle"。
- **arXiv 流行度。** *"a text-plus-popularity score ... beat PGJ"* 对随机负样本成立（0.675 对 0.658/0.603）。对匹配负样本则为 0.634 对 0.629/0.622，处于报告的标准差（≤0.011）之内。照字面成立，但这里的 "PGJ" 指的是*不带*先验的门控 PGJ。带先验时，PGJ 在 arXiv 上得分最佳（0.689/0.697），而基线并未获得先验。细心的审稿人会发现摘要陈述了落败，却没有说明这种不对称。可选："... all beat gated PGJ without a popularity prior"。

#### 6. 有两个句子堆叠的信息太多，难以理解
- *"With the component scores held fixed, this degree gate beats the best constant mixing weight on five text-attributed graphs, also with degree-matched negatives and when each new node ranks all observed nodes, and on a chronological split of ogbn-arxiv once $\tau_0$ may exceed 20."* 这是一个句子外加三个附加条件，其中两个带有 "and"。应拆开：一句讲随机划分的证据，一句讲 arXiv。
- *"on arXiv a text-plus-popularity score and LEAP and DEAL fused with text all beat PGJ"* 既可读作 "LEAP and DEAL fused"，也可读作 "(LEAP) and (DEAL fused)"。应使用逗号："a text-plus-popularity score, LEAP fused with text and DEAL fused with text all beat gated PGJ"。
- *"With the gate, PGJ beats text cosine on all 16 configurations and LEAP on all five graphs"*。"16 configurations" 未定义（图 × 文本编码器），而且 arXiv 上输给 LEAP 的结果在下一句才出现，读者先看到 "beats LEAP" 而后又看到 "LEAP beats PGJ"。应写成 "on all five random-split graphs"。

#### 7. 框架与论文其余部分不同（标题和摘要 vs 正文）
- 标题和摘要如今把论文呈现为一篇度门控论文，这与对照实验所显示的相符。但正文仍把第 2 节（三个定理）、图 2、引言中的 PRH/JEPA 动机、关键词 "JEPA"、异配性（表 2、11）、Mutual-10NN、视图设计因子实验和跨图迁移都花在无标签 PGJ 的叙事上。摘要用一句话概括这一切（那个界），并未提及异配性、带符号预测器、Mutual-10NN 或坏视图对照。
- 这是可以辩护的选择（指南 G.4），但审稿人会看到两篇论文：一篇门控论文，外加正文里一个很长的 JEPA 附录。要么削减正文中的理论和旁支研究以与之匹配，要么在摘要中加一句，说明为什么尽管输给监督方法，无标签路线仍然有趣。目前摘要从未说明读者为什么需要一个无标签的结构分数。
- 术语：标题说 "degree-adaptive fusion"，摘要说 "degree gate" 和 "one-parameter rule"，而正文三者都用，外加 "fusion rule"。应在摘要中一次性说明它们是同一回事（"this degree-adaptive fusion, or degree gate, ..."）。

#### 8. 其他细节
- *"also improves a supervised two-tower model and DEAL over their best constant weight"*：对 DEAL 而言是 10 次中 8 胜 2 平，因此 "improves" 略强。应使用 "improves or matches"，或 "improves in most cases"。在 arXiv 上它并未改进双塔模型（0.584 对 0.586）。摘要中的 "on random node splits" 涵盖了这一点。
- *"but it does not help LEAP"* 是准确的（2 胜、4 平、4 负）。正文承认 *"we have not established what separates them"*。加一句简短的 "for reasons we do not identify" 可以预先回应审稿人的追问。
- 标题中的 "with Text" 较弱。"Text-Attributed Graphs" 是标准说法，也有利于检索。
- 运行标题（`\icmltitlerunning`）省略了 "How Much to Trust Topology" 这一问句，这没有问题。

### 优点（按重要性排序）

1. **它诚实地陈述了自己的负面结果。** 摘要指出了方法在哪里落败：门控对 LEAP 没有帮助，链接监督的结构得分更高，以及在 arXiv 的流行度上，LEAP 和 DEAL 优于 PGJ。这种做法并不常见，使正面结论更可信。显然遵循了记忆笔记中的"准确优先于声明"。
2. **两句话讲清了问题与矛盾。** *"A new node ... arrives with text but no edges ... Yet the existing node at the other end ... often has many edges."* 这是一个真实而直观的张力（指南 G.3），子领域之外的读者也能立刻理解。
3. **贡献一行即可说清，并与标题吻合。** "$w=d/(d+\tau_0)$" 具体、只有一个参数，读者可以直接使用。标题的问句 "How Much to Trust Topology" 与论文所示一致：收益来自加权，而不是编码器。
4. **证据使用了恰当的对照。** "With the component scores held fixed"、度匹配负样本、完整排序，以及机制声明（*"Most of its gain comes from ranking existing nodes of different degrees"*），都与表 `tab:gate_ablation` 和 `tab:gate_candidates` 相符（20/20 和 10/10 的自助法显著胜出，精确度数候选集下 7/10 持平）。
5. **大多数数字经核对无误。** 对文本余弦 16/16（表 1）、PGJ 在全部五个随机划分图上超过 LEAP 和 LEAP+固定 $w$（表 `tab:leap`，幅度 0.011 至 0.086），以及 4 至 20 倍的比值（表 `tab:cost`），均与所述一致。
6. **范围交代清楚。** "On random node splits" 和单独的 arXiv 句子，使论断与其设定保持绑定。


## 第 4 阶段章节评审：引言（含引导图 图 1）

范围：`\section{Introduction}`（main.tex 第 70–91 行）以及引导图/图注（第 80–85 行，`figs/fig0_teaser.pdf`）。我通读了整篇论文和各表，并对照第 4 节和 `tables/*.tex` 核对了发现段落中的每一个数字。引言约 1,230 词。

### 弱点（按重要性排序）

#### 1. 引言和引导图仍称门控是通用的，而论文自己的结果说明并非如此
- 第 2 段："The rule works with any structural score that can compare an existing node with a text-only new node, and we find that it, rather than the structural encoder, is what makes structure useful in cold start."
- 引导图图注："The gate is the paper's main contribution: it beats a constant mixing weight on every graph we test and also improves supervised structural scores"

第 4.3 节说的恰好相反："So the gate is not a general-purpose fusion rule: it improves the two-tower model and DEAL over a constant weight but not LEAP"（表 14：2 胜、4 平、4 负）。在 ogbn-arxiv 上，使用标准网格时门控输给常数权重（匹配负样本下为 $-0.003$ / $-0.020$），只有把网格放宽到 500 之后才胜出，并且在该图上对双塔模型没有帮助（0.584 对 0.586，表 15）。因此，在论文默认协议下，"every graph we test" 对 arXiv 并不成立，而 "works with any structural score" 又被 LEAP 所否定。引言第 4 段确实写了 "carries over to some other structural scores but not all"。这使得第 2 段和图注与第 4 段相矛盾。审稿人初读就会发现。修正：把第 2 段改为 "can be applied to any structural score…; it helps two of the three we test"，并把图注改为 "beats a constant weight on all five random-split graphs"。

#### 2. 动机是逐节点可靠性的叙事，而论文自己的分析否定了它
第 2 段以 "what its neighborhood says is more reliable the more edges it has" 来说明门控的动机。第 4 段随后写道 "we read it as a cross-degree calibration rather than a per-node reliability estimate"，而 §4.3 显示，在同一度数的候选者之间，门控大多与常数权重持平（10 次中 7 次）。各度数桶的线性判别权重上升幅度也远小于门控权重（0.21–0.46 → 0.40–0.57，对比 0.05–0.11 → 0.71–0.90）。所以这里存在真实的冲突，但引言从未把它铺垫出来。它先陈述一个假设，几段之后又说该假设是错的，却没有解释门控为何仍然有效。更有力的框架应是："the obvious reading is reliability; we show instead the gain comes from calibrating structure against text across candidates of different degree"。这是论文最有意思的发现，而目前读起来像是一种含糊其辞。审稿人还会问，"cross-degree calibration" 除了 "partly a popularity prior" 之外还意味着什么。引言应用一句话说明它与流行度有何不同：在匹配负样本下，它优于固定 $w$ + 先验，6 胜 4 平。

#### 3. 门控的新颖性没有与已有工作对照定位
- $w = d/(d+\tau_0)$ 是经典的基于计数的收缩形式：贝叶斯平均、按支持计数对物品-物品相似度进行收缩，以及按交互次数混合内容分数与协同分数的混合推荐器。引言没有引用任何此类先前工作，却把该规则当作新方法。推荐系统方向的审稿人会立刻提出这一点。论文应引用这一脉络，并论证它为何仍是一项贡献，例如依靠那些对照和跨度数发现。
- DEAL 已经用新节点的属性去对照现有节点的结构。这正是第 2 段的洞见（"The new node has no edges, but the existing node often has many"）。引言只在第 3 段把 DEAL 提作结构分数的 "source"。它应当一开始就说明，利用现有节点结构的想法并不新，贡献在于对它该信任多少。

#### 4. 第 3–4 段把引言的大部分篇幅给了论文自称最不重要的部分
论文称门控是主要贡献，并且 "We do not claim that the JEPA structural encoder outperforms supervised link learning"。然而第 3、4 段约 300 词，却在讲柏拉图表征假说、好视图与坏视图、DGI/BGRL/GraphMAE/MaskGAE 的列表、"uniform-node Epps-Pulley regularization"、"GCV… no manual whitening switches"、"Spectral-PPR decomposition"、$P_S$ 以及三个定理。其中好几项是 §3 的方法细节，不属于引言内容（"uniform-node Epps-Pulley regularization"、"no manual whitening switches"、"fit by ridge regression with Generalized Cross-Validation (GCV)"）。

好视图/坏视图的框架同样被论文自己的结果削弱："view design alone has no consistent effect on real graphs"（第 6 段），而 §4.6 说结果 "do not show the practical bad-view penalty predicted by Theorem 2(b)"。第 3 段把好视图当作必要条件提出（"This requires each modality to use good views…"），随后又报告它们没有可测量的差异，这让读者疑惑 JEPA 框架为何还在那里。建议：把第 3 段压缩为两句，讲清为什么需要无标签的结构分数，以及为什么拓扑与文本可以共享一个空间。把编码器、正则项和 GCV 的细节移到 §3。

#### 5. 发现段落中有些声明，表格并不能完全支持
- "popularity alone beats gated \method with random negatives"（第 4 段，arXiv 一句）。胜过 PGJ 的分数是**文本 + 度先验**（0.675，表 15），而不是单纯的流行度。arXiv 上并未报告仅按度数排序的结果。摘要对此表述正确（"a text-plus-popularity score"）。应让引言与之一致。
- "with the same gate the two-tower model and DEAL score higher than \method on PubMed, WikiCS and BookHis"。对两个 PGJ 变体并非都成立：在 WikiCS LLM2Vec 上，融合后的 Spectral-PPR（0.564）优于带门控的双塔（0.557，表 6）；而在 WikiCS 的匹配负样本下，Spectral（0.599）与 DEAL + gate（0.598，表 12）持平或略占优。应写成 "mostly score higher"，或点名 SIGReg-JEPA。
- "On a chronological split of ogbn-arxiv the gate still beats a constant weight once its $\tau_0$ grid is widened"。这个网格是在默认网格失败之后才放宽的。这是一次在看到测试划分表现之后（或至少在默认网格失败之后）才决定的协议更改，而且 arXiv 上基线的门控仍使用窄网格（表 15 图注）。引言却把它当作成功呈现。要么加以标注（"only after widening the grid, which we did for PGJ but not for DEAL or the two-tower"），要么从要点中删去。
- 引言还遗漏了两点：在 arXiv 上门控不再帮助双塔模型，以及 SIGReg-JEPA 在那里的训练比双塔和 DEAL 更慢（297 秒对 70 秒 / 190 秒）。缺了这些，"trains 4 to 20 times faster" 读起来像是无标签训练在整体上具有成本优势。而 §4.3 自己的结论是 "label-free training as such is not cheaper"。应说明快的是 "training-free Spectral-PPR"，并注明 SIGReg-JEPA 并不快。
- "structure alone carries almost no signal below a few observed edges"（第 5 段）。表 8 显示，仅在 Cora/CiteSeer/PubMed 的 $d_u=0$ 处接近零（Cora 在 $d_u=1$ 时已达 0.138）。在 WikiCS 上它直到 $d_u$ 为 8–15 时都接近零（0.071）。应写成 "at $d_u = 0$, and on WikiCS up to about 15 edges"。
- "0.006 to 0.057 Mean Reciprocal Rank" 核对无误（表 13 给出 BookHis Spectral 匹配为 +0.006；表 10 四舍五入为 0.007）。4–20 倍、43–59 倍、DEAL 8/10、LEAP 2/10、双塔 7/7、文本余弦 16/16 以及 6 胜/4 平的声明，对照表 1、6、7、10、12 和 14 均无误。

#### 6. 最后一段把负面结果呈现为正面结果，并且未加说明地混用了不同协议
- "one orthogonal map transfers zero-shot across disjoint graphs with up to 98.7\% retention"。§4.9 称其为 "a negative result"：原始目标文本余弦在全部六个图对上都优于 $Q_{\mathrm{src}}$，且 $Q_{\mathrm{src}}$ 与不使用边的源文本 PCA 表现相当。在引言中只引用最好情形的保留率而不提负面基线，正是审稿人会指为夸大的那类声明。（表 3 显示的也是 99%，而非 98.7%；应使数字一致。）要么删去该声明，要么写成 "retains up to 99% of a target-fitted map but never beats text cosine"。
- "3.1\% paired anchors suffice to beat text cosine on WikiCS" 使用的是另一个更简单的对齐器（§4.8），而不是 PGJ 的 GCV-Ridge-Polar。引言没有说明这一点。
- "Pearson $r = 0.926$ across 60 configurations" 来自使用 "the earlier aligner" 运行的扫描，并且包含 Platonic-Wiki-BERT。引言同样没有说明。
- "lifts MRR by 39\% to 69\% over the structure-only scores of an earlier, unregularized version of the pipeline" 是与作者自己早期的消融实验比较，同时改变了对齐和打分。读者无法解读。自然的比较对象应是文本余弦（例如 Wisconsin 上 0.304 对 0.121），或表 11 中带符号与不带符号的对照，后者隔离出了 $P_S$。应使用其中之一。

#### 7. 发现段落过于密集，难以阅读
仅第 4 段就约 330 词，包含大约 20 个数字、若干条件（随机/匹配/完整/精确度数负样本）和五种方法。读者无法从中得到要点。既没有贡献列表，也没有一句话的结果。建议结构：(i) 3 项的贡献列表（门控加对照；无标签 PGJ 分数；理论），(ii) 每项 2–3 个关键数字，(iii) 一句诚实的局限说明（链接监督的结构是更强的输入；arXiv）。把逐基线的计数（8/10、2/10、6 胜 4 平）移到 §4。这样第 5、6 段读起来就像一份次要结果的清单，审稿人会略读。应各压缩为一句，或移入一句 "further findings"。

引言还几乎逐字重复了摘要的大部分（门控公式、16 种配置、4–20 倍、arXiv 的保留意见）以及结论。适度的重复是正常的，但同样的数字出现三遍就太多了。

#### 8. 第 1 段对空白的表述
"Standard graph neural networks… rely on local neighborhoods or common-neighbor sketches, which vanish when a query node has degree zero." 带自环的 GraphSAGE 和 GCN 仍使用新节点自身的特征，因此它们退化为特征 MLP，而不是消失。论文自己的 GraphSAGE-ColdStart 基线也能给出分数。应写成 "lose their structural signal" 或 "reduce to a feature-only model"。此外，引言引用 `wang2025generalization` 来说明应用（"citation discovery, recommendation, and knowledge organization"）。那是一篇基准论文，因此应补一个应用方面的引用，或改写措辞。

#### 9. 较小的问题
- "Experiments across 285 synthetic worlds and five Text-Attributed Graphs (TAGs) support three main findings"。三项发现都没有用到合成世界。应把它们与理论放在一起提及。
- "Platonic Graph Alignment (\method), our label-free structural score (its encoder and map use no link labels or negative edges; the gate's $\tau_0$ is still chosen on validation links)"。冗长的括号打断了定义句。应另起一句。此外，缩写 PGJ 与 "Platonic Graph Alignment" 不吻合（它对应的是仓库名 "platonic-graph-jepa"）。审稿人会注意到缩写不匹配。
- "(Figure~\ref{fig:teaser})" 被附在异配性/$P_S$ 一句上，但引导图并未展示异配性。应把引用移到介绍门控的第 2 段。
- MRR 首次出现是在第 4 段的括号内拼写出来（"0.006 to 0.057 Mean Reciprocal Rank, MRR"）。应更早或更清晰地定义。
- "Mutual-10NN alignment… ranks the best text encoder first in sample"。有所保留是好的，但应说明是多少种情形（10 中的 10）以及它使用的是早期对齐器。
- 引言对双塔模型说 "seven configurations"，却没有说明这些比较没有自助法检验（Cora 上的增益为 0.014 MRR）。其他地方的门控对固定 $w$ 的声明是有置信区间的。

#### 引导图（fig0_teaser）
- 优点：两栏版面干净，配色一致（结构为紫色，文本为蓝色），公式在图中，面板 (b) 使门控的形状一目了然。
- 图注被首页读者尚无法理解的方法术语压得太满："good-view JEPA over distinct PPR node pairs trained with uniform-node SIGReg"、"$Q Q^\top = I_k$"、"calibrated on random observed pairs"。引导图应承载门控的想法。应把编码器细节移到算法 1 / §3。
- 图注的最后一句夸大了（见弱点 1）。
- 面板 (b) 显示 $\tau_0 \in \{1.5, 3, 8\}$，但论文从未说明验证集在五个图上选出了哪些 $\tau_0$ 值。arXiv 选了 50，LEAP 在 20 处饱和。如果典型取值更大，"hubs: mostly structure" 的图示就有误导性。应在图注或正文中说明所选范围，或画出所选值。
- 面板 (a)："Frozen Text LM" 对 Amazon/WebKB 上使用的 FastText 和词袋输入并不准确，这点较小。从 "$t_u, t_v$" 指向 Q 的箭头模糊了在观察到的锚点上拟合 Q（$t_u$）与将其应用于 $t_v$ 之间的差别。加一条虚线的 "fit on anchors" 箭头可以让训练/测试的分离清晰可见，而这种分离是泄漏防护的关键保证。
- 结构分数被画成 $\langle P_S s_u, Q t_v\rangle$，而方法中会对二者做中心化和归一化。作为示意图这没有问题。

### 优点（按重要性排序）

1. **对引言而言，范围界定异常诚实。** 它明确指出无标签结构并不是门控最强的输入（"Label-free structure is not the strongest input to the gate"），门控对 LEAP 无效，以及 arXiv 的时间划分使排名相对链接训练的基线发生了反转。这建立了信任，也与实验所示一致。
2. **中心思想清晰、简单、可检验。** 问题 "how much should a cold-start scorer trust it, and when?" 加上一个单参数的答案，易于陈述和记忆。标题与之吻合。它的出发点，即新节点没有边而现有端点有边，这种不对称是直观的。
3. **核心声明建立在设计良好的对照之上。** 固定各分量分数、度匹配负样本、流行度先验、完整排序和精确度数候选集。引言报告了这些对照，而不只是主表，从而抢先回应了显而易见的"这只是流行度"的质疑。
4. **数字经得起核对。** 引言中几乎每一条定量声明都与表格相符（例外见弱点 5）。
5. **第 1 段把问题讲得简洁。** 严格的零边冷启动，以及纯文本打分器为何是默认的退路。
6. **一张好的引导图。** 它让门控的形状和双分支流程一目了然。


## 第 4 阶段章节评审：理论分析（第 2 节，定理 1–3，图 `fig:theory`）

范围：`\section{Theoretical Analysis}`（main.tex 第 93–164 行）、附录 A 中的证明（第 414–481 行）以及 `figs/fig2_theory_verification.pdf`。我还检查了论文其余部分如何使用本节：引言、方法、实证研究、相关工作和局限性。

### 弱点，按重要性排序

#### 1. 理论并未触及论文的主要声明，即度门控，却位于正文中方法之前
- 摘要、引言、图 1 图注（"The gate is the paper's main contribution"）和结论都把度门控 $w = d/(d+\tau_0)$ 作为贡献。第 2 节从未提及度数、$w$ 或 $\tau_0$。局限性部分承认了这一点（"it does not derive the degree gate"）。定理 2(a) 对 $u \sim p$ 取平均，因此恰恰掩盖了催生门控的各度数之间的差异。
- 这些定理涵盖的是无标签 PGJ 分数。论文自己的结果表明这部分是次要的："We do not claim that the JEPA structural encoder outperforms supervised link learning"，并且带门控的 DEAL 或双塔模型在较大图和 arXiv 上优于 PGJ。
- 效果：审稿人在读到方法之前要读约一页谱理论，然后才得知所推销的结果并不依赖于它。建议：(i) 将第 2 节移到附录，在方法中保留一段文字加一个非正式命题；或 (ii) 增加对门控本身的分析。例如，当结构估计的噪声方差按 $1/d$ 缩放时，$d/(d+\tau_0)$ 就是后验均值的收缩权重。不过要注意，论文自己的发现是门控为 "a cross-degree calibration … not … a per-node reliability estimate"，这与朴素的可靠性推导相悖。有用的分析必须对依赖度数的基准率建模。方案 (i) 成本更低，也能为这篇很长的论文腾出版面。

#### 2. 这些假设对实际部署的流程并不成立，且有几项在定理陈述中只是隐含的
- **冻结的文本编码器不是 $\Pi_T$ 上的 JEPA 最小化器。** 定理 1 需要 "$f_T^\star$ … population minimizers of the whitened identity-predictor JEPA objective on … $\Pi_T$"。部署的文本编码器（SBERT、LLM2Vec、OpenAI emb-3、RoBERTa）是预训练且冻结的，从未在该图潜在状态的语义视图对上训练过。论文从未说明对引文图而言 $\Pi_T$（"positive semantic view pairs $(x,x')$"）是什么。
- **共享边缘分布。** $K_S$ 和 $K_T$ 都用同一个 $D = \mathrm{diag}(p)$ 归一化，且只有当两个对分布的边缘分布都是 $p$ 时，特征值才位于 $[-1,1]$，平凡特征向量才是 $D^{1/2}\mathbf 1$。这是主要假设，却没有出现在任一定理陈述中。它只出现在局限性中（"share one marginal"）。
- **"directly motivates our uniform-node regularization" 夸大了这一联系。** 在证明中，$\mathbb E\|h(z)-h(z')\|^2 = 2k - 2\,\mathrm{tr}(F^\top K F)$ 仅当白化测度等于对的边缘分布时才成立。第 3.2 节中的均匀节点 SIGReg 在均匀节点测度下白化，而不变性项仍作用于按度数加权的 PPR 对。该目标在任一测度下都不再是定理 1 所分析的那个目标。这种做法是一个合理的启发式，但理论并未为其提供依据；该句应改为 "suggests"。
- **部署的估计器与被分析的不同。**
  - 部署的 $Q$ 是作用于原始文本的 $k \times d$ 行正交归一的先岭回归后极分解映射。定理使用的是作用于 $k$ 维 $f_T^\star$ 上的 $Q \in O(k)$。
  - Spectral-PPR 使用 $A_\tau = (D+\tau I)^{-1/2}A(D+\tau I)^{-1/2}$ 并配以 PPR 变换，而不是 $D^{-1/2}\Pi D^{-1/2}$。
  - SIGReg 推动分布趋向高斯分布，而不是施加硬约束 $F^\top F = I$，并且其后还有一个传播步骤。
  - 异配性的 $P_S$ 是 "a symmetric ridge structural link operator … fit on $E_{\mathrm{obs}}$"，或是一个明确称为 "heuristic" 的对称化批岭回归，而不是 $P^\star(F) = F^\top K_S F$。
  局限性部分指出了其中一些差距。第 2 节应在一个假设段落中列出这些差距，以免读者把这些定理当作 PGJ 的保证。
- **相关工作因此夸大了结论。** "a single global orthogonal map $Q$ backed by spectral error bounds" 并不准确，因为这些界并不涵盖所部署的 $Q$。

#### 3. 定理 2(b)：坏视图算子是被断言的而非推导出来的，并且似乎与自身的设定相矛盾
- 陈述称坏视图目标 "pairing two corruptions of the same node … induces the product operator $K_{\mathrm{bad}} = K_S \otimes K_\nu$"。同一节点的两次破坏共享 $z$，因此世界因子应是恒等算子（或增广核），而不是链接核 $K_S$。证明从未推导为何出现 $K_S$（"Under bad-view same-node augmentation, the Kronecker product eigenvalues are $\lambda_i^{(S)}$ for pure world modes…"）。
- 如果所设想的模型是 "edge-drop message passing diffuses along $K_S$"，则需要把它作为假设陈述出来。
- 下界论证把 $\mathcal Z \times \mathcal N$ 上的 $V_S$ 与 $\mathcal Z$ 上的 $V_T$ 作比较。必须先提升文本因子（$V_T \otimes \sqrt{\pi_\nu}$），$\|V_S - V_T Q^\top\|_F$ 才有意义。这一点没有说明。
- 实证上，第 4.6 节发现 "view design shows no consistent effect"，并且结果 "do not show the practical bad-view penalty predicted by Theorem 2(b)"。一个没有真实数据支持、而且针对论文自己称其无信息量的基线的正文定理，很适合移到附录。

#### 4. 陈述与证明不符，以及证明中的小错误
- **定理 1，$Q^\star$ 的公式有误。** 证明写道 "$F_S^\star = F_T^\star Q^{\star\top}$ with $Q^\star = R_S R_T^\top$"。在 $F_S = V R_S$、$F_T = V R_T$ 的情况下，正确公式应为 $Q^\star = R_S^\top R_T$：$F_T Q^\top = V R_T R_T^\top R_S = V R_S$。按所印的 $Q^\star$，$F_T Q^{\star\top} = V R_T R_T R_S^\top$，一般不等于 $F_S$。
- **定理 2(a)，旋转被悄悄设为恒等。** 证明写道 "$\Delta_{\mathrm{mat}} = D^{1/2}(H_T Q^\top - H_S) = V_T Q^\top - V_S$"。这等于设 $F_m = V_m$ 而未加说明。定理 1 只给出 $F_m = V_m R_m$，所以对给定的 $Q$，用 $V_S, V_T$ 表示的恒等式只有在 $Q$ 和 $P_S$ 吸收了各个 $R$ 之后才成立。要么定义 $f^\star$ 使 $F^\star = V$，要么用 $F_S, F_T$ 来陈述 (a)。
- **定理 3 第 1 部分。**
  - 陈述说 "at least $k$ positive modes"，而证明说 "at least $k$ non-negative modes"。
  - "strictly increases the loss above $2k$" 不够精确。负模态使损失相对于最优值升高，但不一定高于 $2k$。
  - 界 $(\sum_{\lambda_i<0}\lambda_i^2)^{1/2}$ 是 $K_S$ 到半正定锥的距离（Higham 型投影），而不是 Eckart–Young。
  - 该界对*任意*半正定矩阵都成立，与训练无关，因此 "Any positive-semidefinite link decoder *then* incurs" 错误地暗示它来自恒等预测器训练。
  - "link-kernel error" 和 "positive-semidefinite link decoder" 在陈述中均未定义。
- **定理 3，平凡模态。** "$K_S$ be a general symmetric graphon kernel" 且按 $|\lambda|$ 排序：若 $K_S = D^{-1/2}\Pi D^{-1/2}$，则平凡特征值 1（在二部分量上还有 $-1$）总是模最大，会被选中。定理 1 通过中心化去掉了 $v_0$；定理 3 应陈述同样的中心化约束。
- **定理 1，冗余的间隙条件。** "Suppose $\delta_k > 0$. If $\Pi_S=\Pi_T$ and $\gamma_k>0$" 是冗余的：当 $\Pi_S = \Pi_T$ 时，$\delta_k = \gamma_k$。此外，用 "two-sided spectral gap" 来称呼两个矩阵之间的交叉间隙并不恰当。
- **定理 1，$Q^\star$ 的唯一性。** "there exists a unique orthogonal matrix $Q^\star$"：仅对一对固定的最小化器唯一，因为最小化器本身只在 $O(k)$ 意义下被定义。应说明这一点。

#### 5. 符号冲突和未定义的术语使本节难以理解
- **一个符号，多重含义：**
  - $D$：第 2 节中为 $\mathrm{diag}(p)$，在 $A_\tau = (D+\tau I)^{-1/2}\ldots$（第 3.2 节）中为度矩阵，另外 $D_S, D_T$ 表示边缘分布。
  - $d$：度数 $d_u$ 和文本维度（$f_T(x_u) \in \mathbb R^d$，"$d = 1703$"）。
  - $M$：潜在状态数和 SIGReg 方向数。
  - $\lambda$：特征值、岭惩罚和 SIGReg 权重。
  - $\beta$：干扰保留 $\beta_\nu$ 和流行度先验系数 $\beta\log(1+d_u)$。
  - $\rho$："world-explained fraction" 和 Spearman $\rho$。
  - $m$：模态指标（$m \in \{S,T\}$）、锚点数和均值 $m_S, m_T$。
  - $\tau$（谱正则项）与 $\tau_0$（门控）并列。
- **对象在不同层级之间混用：** 节点 $u$、文本 $x$ 和状态 $z$ 被交替使用。例如，"$Q^\star f_T^\star(x) = f_S^\star(u)$ for every node rendering state $z$"，以及用 $f_S^\star(v)$ 表示 $h_m:\mathcal Z\to\mathbb R^k$。从节点到状态的映射（$u \mapsto z_u$，$x_u \sim$ 给定 $z_u$ 的文本）应当只写一次，并且应把 $f$、$h$、$F$、$H$ 缩减为两个符号。
- **未定义或不标准的术语：** "algebraic eigenvectors"（指按带符号值而非按模排序）、"node rendering state"、"nuisance-bearing modes"、$k_{\mathrm{nuis}}$、"world-explained fraction $\rho$"（在图注和正文中使用，却从未定义）以及 "link-kernel error"。
- **预测器有多个名称：** $P$、$P_S$、$P^\star(F)$、$P^\star(Z)$、$\tilde P(Z)$。定理 2 使用 "$P_S$ … any structural link operator"，而定理 3 的标题把学得的预测器称作 $P_S$。只需说明一次链接分数 $\langle P_S s_u, s_v\rangle$ 使用的是定理 3 中的预测器，就能把二者联系起来。

#### 6. "Graphon" 是该模型的错误名称
- 该模型是带有一个对分布的 $M$ 个潜在状态的*有限*集合，即分块或马尔可夫核模型，而不是 graphon（$W:[0,1]^2\to[0,1]$）。
- "Latent-Position Graphons" 和 "general symmetric graphon kernel" 会招致理论方向审稿人的反对。应使用 "finite latent-state model" 或 "stochastic block model"，或为这一术语提供依据，例如将其视作阶梯函数 graphon。
- 引言中的句子 "Under a latent-position graphon model, we prove…" 存在同样的问题。

#### 7. 图 `fig:theory` 及其文字验证的是已证明的不等式，而不是检验假设
- **面板 (a) 和定理 2(a) 的检验。** "Zero violations … across 285 random finite graphon worlds" 检验的是一个已被证明的不等式，因此只能说明代码与证明一致。经验值与界的比值中位数为 0.042，说明定理 1 的界大约松了 24 倍，而这一点没有讨论。定理 2(a) 是一个精确恒等式再加上一个算子范数步骤，因此那里 "0/285 violations" 在构造上就是预期的。
- **更有用的做法：** 在真实图上测量这些假设是否成立，或者该界是否与 MRR 同步变化。例如：估计 Spectral-PPR 的 $\delta_k$，或把锚点上的 $\|V_S - V_TQ^\top\|_F$ 与 MRR 联系起来。
- **面板 (b) 可能存在不一致。** 橙色的坏视图曲线在 $\beta \approx 0.10$ 处明显下降，位于虚线阈值 $\beta = \lambda_k = 0.135$ 的*左侧*。从字面上看，这与定理相矛盾；这很可能是间距为 0.05 的网格上 `steps-pre` 的绘图假象。应检查并用 `where='post'` 或加标记重新绘制。
- **面板 (b) 第二次下降未获解释。** 第二次下降（$\beta \approx 0.75$ 处 $\rho$ 从 0.75 降到 0.25）在图注和正文中均未解释。
- **面板 (c) 的名称和缺失的细节。**
  - 图例名称（"Signed Spectral JEPA + $P_S$"、"Bilevel SIGReg + $P^\star(Z)$"）与图注和正文（"signed spectral JEPA"、"neural bilevel SIGReg + $P^\star(Z)$ JEPA"、"our neural bilevel predictor JEPA"）不同。
  - 正文从未说明合成 "text" 是如何生成的，而要理解 "text cosine scores below random" 就需要这一点。
- **引言中的 "285 synthetic worlds"。** "Experiments across 285 synthetic worlds and five TAGs support three main findings" 把全部关于真实图和门控的发现记在了合成世界名下。

#### 8. 对没有理论背景的读者缺乏直觉说明或路线图
- 本节一开始就直接给出定义，没有一句话说明这三个结果有何用途，或各自支持哪项方法选择：
  - 定理 1：为什么用正交映射把拓扑对齐到文本是合理的。
  - 定理 2(a)：为什么对齐质量对分数很重要。
  - 定理 3：为什么按 $|\lambda|$ 选择模态并使用带符号的 $P_S$。
- 应增加一段简短的引导段落，并在每个定理之后加一句通俗易懂的话进行总结。定理 2 之后那段很好的保留意见段落是同类中唯一的一个。
- "Appendix A contains full proofs of all three theorems" 被埋在一个定义段落的末尾。应将其放入引导段落。
- 第 2 节向前引用方法部分来介绍 $P_S$、均匀节点 SIGReg 以及 "the symmetric operators used in Section 3"。读者在这些被定义之前就遇到了它们。

#### 9. 后面的章节声称理论经过了检验，但实际并没有
- "Platonic-Wiki-BERT … tests Theorem 1 under deliberate view-kernel mismatch" 和 "Two empirical negative controls delineate the theoretical boundary of Theorem 1"（Roman-empire）。两者都没有测量 $\|K_S - K_T\|_F$ 或 $\delta_k$，而且证明本身也指出 Mutual-10NN 只是代理量，"and we do not prove a bound connecting the two"。
- 应将两处措辞改为 "is consistent with" 或 "illustrates"。

#### 10. 这些定理的新颖性有限；应说明什么是新的
- 定理 1 是把 Davis–Kahan 应用于 Balestriero 和 LeCun 的白化 JEPA 谱结果。
- 定理 2(a) 是一个两行的恒等式。
- 定理 2(b) 重述了同一来源中好视图/坏视图的干扰论证。
- 定理 3 第 2 部分是最具原创性的部分：闭式的内层预测器把问题归约为 $\max\|F^\top K_S F\|_F^2$，并且具有不变子空间最优性。
- 相关工作称先前的工作留下了 "learned non-identity predictors open"。应把这一点作为正文中唯一的定理，其余的标注为改编，以免审稿人把整节判断为重新包装。

### 优点，按重要性排序

1. **对范围交代清楚。** 定理 2 之后的段落（"It is not a ranking guarantee…"、"it treats the nuisance as independent of the latent state, which need not hold for degree"）和局限性的第五项说明了理论不涵盖什么。理论方向的审稿人看重这一点，并且这预先化解了最明显的质疑。
2. **定理 3 驱动了一个经过检验的设计选择。** 它预测按模长选择模态需要带符号的预测器。表 11 在 WebKB 上证实了这一点："Keeping magnitude modes without $P_S$ is the worst variant on every graph"，并且带符号的编码器在全部三个图上都提高了融合后的 MRR。这是理论与方法之间最清晰的联系。
3. **定理 3 第 2 部分是一个有用且正确的结果。** 闭式的 $P^\star(F) = F^\top K_S F$、约化目标 $k - \|F^\top K_S F\|_F^2$，以及两步等式论证（对 $K_S^2$ 用 Ky Fan 加不变性）都是可靠的。并列情形和旋转等变性处理得很细致（"When magnitudes tie at the cutoff, this subspace need not be unique"）。
4. **定理 2(a) 是精确恒等式，而不仅仅是一个界。** 这使它可用作诊断工具，并且该结果被如实界定为相对于结构预言机的误差。
5. **证明简短、完整，且大体正确。** 它们易于核查。所发现的错误（$Q^\star$ 公式、隐含的 $R = I$、Eckart–Young 的归属）都是局部的，容易修正。
6. **数值检验和真实数据对照都报告了负面结果。** 面板 (c) 显示恒等预测器处于随机水平，并且在强异配性下文本低于随机水平，使异配性的动机变得具体。第 4.6 节公开报告了定理 2(b) 的惩罚没有出现在真实图上，而不是将其隐藏。
7. **定理 2(a) 陈述了对称 $P_S$ 的情形，而证明保留了一般的 $P_S$，** 因此结果同时涵盖恒等算子和带符号算子。


## 第 4 阶段评审：第 3 节 "Method"（含算法 1 和附录 B）

范围：`\section{Method}`（main.tex 第 166–233 行）：引言段落、§3.1 "How Much to Trust Structure: Degree-Adaptive Fusion"、§3.2 "Topology-Only Structural Encoders"、§3.3 "Aligning Structure to Text"，以及算法 1。我对照附录 B "Implementation Details and Hyperparameters" 以及 §4 如何使用该方法进行了检查。我通读了整篇论文以了解上下文。

### 弱点（按重要性排序）

#### 1. 度门控是声称的主要贡献，却在方法一节中描述不足
§3.1 只有一个动机段落、一个公式和一个段落。读者应用或评判该门控所需的一切要么缺失，要么散落在 §4 和附录 B 中：
- **τ0 的网格和范围不在方法一节中。** 它只说 "the single scalar $\tau_0$ is chosen on validation cold-start nodes"（以及算法 1："select $\tau_0$ on $V_{\mathrm{val}}$"）。网格 `$\tau_0 \in \{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}$` 只出现在附录 B。网格对结果很重要：在 arXiv 上，验证集在每个随机种子上都选了 20，即网格的上界，而门控随后输给常数权重。论文只对 PGJ 把网格放宽到 500（§4 "Chronological arrival"，表 15 图注："DEAL's gate and the two-tower's use the grid $[0.1, 20]$"）。对于 LEAP，τ0 在每个划分上也都位于网格顶端。所以网格上界实际上是第二个超参数。方法一节应说明网格，说明它为 arXiv 放宽过，并说明实践者应如何选取范围（例如相对于所观察度数的均值或中位数）。摘要中的 "once $\tau_0$ may exceed 20" 把读者引向一个方法一节并未给出的定义。
- **选择准则不完整。** 附录 B 说 "selected strictly on validation cold-start MRR"。论文从未说明验证 MRR 使用哪个候选集（500 个随机负样本还是 100 个度匹配负样本），也没有说明在度匹配和完整排序评估中 τ0 是否重新选取（表 10 图注："validation edges ... held fixed"）。也没有说明 τ0 是按随机种子、按编码器还是按文本编码器选取。
- **所选的 τ0 值从未报告**，五个主要图都没有，只报告了 arXiv（50）和 LEAP（20）。读者会想知道 τ0 是否随图的密度变化（WikiCS 平均度数 25，Cora 约 2）。这也能支持 "cross-degree calibration" 的解读。
- **校准含糊不清。** "The scalar calibration moments $(\mu_S, \sigma_S, \mu_T, \sigma_T)$ are estimated strictly on random non-isolated pairs inside $V_{\mathrm{obs}}$." 对于两个已观察节点，计算的是哪种结构分数：$\langle P_S s_u, s_{u'}\rangle$（结构–结构）还是 $\langle P_S s_u, Q\,t_{u'}\rangle$（结构–映射后的文本，即测试时所用的形式）？两者的分布不同，而 z 标准化决定了 τ0 所权衡的相对尺度。附录 B（"LEAP port"）还写道 "LEAP is z-scored on random **validation** pairs before fusion, like \method's scores"，这与 §3.1 的 "inside $V_{\mathrm{obs}}$" 相矛盾。二者必有一个有误，或者各方法的协议不同。
- **没有通用形式。** 引言说该规则 "applies to any structural score"，但公式 (fused) 只用 PGJ 的 $\langle P_S s_u, \hat{s}_v\rangle$ 写出。§4 把门控应用于双塔、DEAL 和 LEAP 的分数，因此一个通用表述会使其可复用：$w(d_u)\,z(s_{\text{struct}}(u,v)) + (1-w(d_u))\,z(\cos(t_u,t_v))$，其中 $z(\cdot)$ 为校准。
- **融合对 new-to-new 链接未作定义。** §3.3 定义了仅结构的 new-to-new 分数 $\langle P_S \hat{s}_{v_1}, \hat{s}_{v_2}\rangle$，但融合分数需要 $d_u$。当 $d=0$ 时门控退化为文本，这使 Q 对 new-to-new 融合无关紧要。应说明这一点，或说明融合只用于 new-to-existing 链接。

#### 2. §3.1 的动机把门控说成可靠性估计，而 §4 随后予以否定
§3.1 用逐节点方差来说明门控的动机：WikiCS 上 "observed structural vectors $s_u$ have low variance"，以及 "low-degree nodes carry higher structural variance"。标题说的是 "How Much to Trust Structure"。但 §4（"Where the gate's gain comes from"）的结论是 "We therefore read $w(d_u)$ as a degree-dependent calibration of structure against text across candidates, not as an estimate of how reliable each node's structure is"。结论部分也这样说。方法一节应给出论文最终所支持的动机，或者至少说明方差的叙事是最初的直觉，而 §4 对其作了修正。关于方差的声明在论文中也没有任何证据或引用；没有任何一张表报告每个度数的结构方差。

函数形式 $d/(d+\tau_0)$ 同样没有说明动机。它有一种自然的解读，即收缩或可信度权重（类似经验贝叶斯或 Bühlmann 可信度中的 $n/(n+k)$，τ0 为伪计数）。用一句话说明这一点，或说明为何选这一形式而不选例如 $\log d$ 上的 logistic，都会有帮助。§4 与逐度数的 logistic 拟合做了比较，但方法一节没有说明该形式是事先固定的。

#### 3. 仅凭方法一节加附录 B，无法重新实现关键部分
- **嵌入维度 $k$ 从未被说明为超参数。** 它只出现在动机句 "Evaluating text similarity only inside a $k = 128$ subspace" 之中。异配性一节暗示 WebKB 上 $k=32$（"top 32 adjacency eigenvalues"），而跨图一节使用 64（"a 64-dimensional text subspace"）。附录 B 没有给出各数据集的 $k$。
- **"one regularized degree-smoothed propagation step on $G_{\mathrm{obs}}$"** 出现在 §3.2、算法 1、附录 B 和因子对照实验中，却从未被定义：没有公式、没有正则项、没有自环权重。因子实验一节表明它携带了真实信号（"its score comes entirely from the post-training propagation step (0.126 on Cora ...)"）。它是方法的一部分，需要一个公式。
- **同配情形下的 SIGReg-JEPA 目标没有写出。** 不变性项（$f_S(u)$ 与 $f_S(v)$ 之间的 MSE？）及其与 SIGReg 的权重，只给出了双层变体的形式（"We minimize $\mathbb{E}\|P^\star(Z) z_u - z_v\|_2^2 + \lambda \, \mathcal{L}_{\mathrm{SIGReg}}(Z_{\mathrm{unif}}) / B$"）。缩放令人困惑：公式 (SIGReg) 乘以 $B$，双层损失又除以 $B$，而附录 B 对一个变体给出 "SIGReg weight $0.05$"，对另一个给出 "$2.0 / B$"。"Scaling the integral by batch size $B$ maintains full effective rank against mean squared error (MSE) invariance" 这句话难以解析，也没有依据。
- **同配图上的 $P_S$ 是什么从未说明。** §3.2 只在 "On heterophilic graphs ... fit a symmetric ridge structural link operator $P_S$ strictly on $E_{\mathrm{obs}}$" 中定义了 $P_S$。然而公式 (fused)、§3.3 和算法 1（"Compute structural embeddings ... and operator $P_S$"）到处都使用 $P_S$。跨图一节暗示 $P_S = I$（"With an identity link operator"）。应对同配编码器明确 $P_S = I$。还应说明异配性 $P_S$ 的岭目标和惩罚，以及双层编码器在推理时使用哪个 $P_S$（最后一个批次的 $P^\star(Z)$？还是全数据重新拟合？）。
- **Spectral-PPR 公式。** 在 "$s_u = \sqrt{|V_{\mathrm{obs}}|} \, V_{u,k} \odot |\tilde{\lambda}_k|^{1/2}$" 中，下标 $k$ 读起来是第 $k$ 个模态，而不是第 $1..k$ 个模态。应写成 $V_{u,1:k} \odot |\tilde{\boldsymbol\lambda}_{1:k}|^{1/2}$。也没有说明是否去掉 $A_\tau$ 的首个（平凡或近平凡）特征向量，而理论要求这样做（"top-$k$ non-trivial"）。
- **默认的锚点集。** 算法 1 以 "anchors $\mathcal{A} \subseteq V_{\mathrm{obs}}$" 作为输入，但 §3.3 和附录 B 都没有说明主要结果使用哪些锚点。考虑到图 3 中的 "$m = \mathrm{All}$"，大概是所有非孤立的已观察节点。
- **随机游走对采样器的 "Epoch"** 未定义（附录 B："120 epochs on Cora ..."；§4："a capped number of PPR-walk steps"）。应给出每个 epoch 的步数或对数，以及主要运行所用的嵌入初始化（只有因子对照给出了标准差 1.0）。

#### 4. 顺序和前向引用使 §3.1 作为开篇难以阅读
把主要贡献放在最前面是合理的，但 §3.1 在 $s_u$、$P_S$、$\hat{s}_v$ 和 $\bar t$ 被定义之前就用到了它们（"where $\hat{s}_v$ is the new node's text mapped into the structural space (Section~\ref{sec:alignment})"）。划分记号 $V_{\mathrm{val}}, V_{\mathrm{test}}$ 在 §3.3 和算法 1 中使用，却到 §4.1 才定义。§3.1 的第一段多半是带前向引用的结果（"outperforms text cosine and the Sup-MLP baseline, though not a tuned two-tower text model (Section~\ref{sec:two_tower})"），而不是方法。有两种选择：
(a) 以一个简短的问题设定段落开头（划分、$d_u$、通用结构分数 $s(u,v)$、文本余弦），使 §3.1 自成一体且具有通用性。这样 §3.2–3.3 就成为 "PGJ: one label-free structural score"。
(b) 仍把 §3.1 放在最前面，但完全以通用分数的形式书写。
无论哪种方式，也都能解决弱点 1 中门控只用 PGJ 的术语书写的问题。

#### 5. 术语和符号不一致且被重载
- **方法一节中从未出现 "Gate"**，而摘要、引言、§4 和结论都称其为 "the degree gate"。方法一节使用 "degree-adaptive fusion"、"mixing rule" 和 "fusion"。应在 §3.1 引入 "degree gate"，因为这是论文对主要贡献的称呼。
- **缩写与名称不符**："Platonic Graph Alignment (\method)"，其中 `\method` = PGJ（引言和算法 1 图注）。读者会去找 "J"。
- **"Regularized Spectral-PPR oracle"**（§3.2 段落标题）："oracle" 在这里是错误的。这是一个普通的、可部署的编码器，而定理 2 已经把 "structural oracle" 用于能看到未见节点的边的 $L^\star$。别处它就叫 "Spectral-PPR"。
- **编码器名称不一**："Uniform-marginal neural SIGReg-JEPA"、"uniform-marginal SIGReg-JEPA"、"SIGReg-JEPA"、"neural SIGReg-JEPA"、"symmetric bilevel SIGReg + $P^\star(Z)$"、"symmetric neural bilevel"、"neural bilevel SIGReg + $P^\star(Z)$ JEPA"。每个编码器应只选一个名称。
- **被重载的符号**：
  - $d$：文本维度（"$f_T(x_u) \in \mathbb{R}^d$"、"$d = 300$"）对比度数（$d_u$；而引言和摘要写 "$w = d/(d+\tau_0)$"，裸 $d$ 指度数）。
  - $M$：潜在状态（§2）对比 SIGReg 切片（§3.2）。
  - $\lambda$：特征值对比岭惩罚（$W_\lambda$）对比 SIGReg 权重（$\lambda\,\mathcal{L}_{\mathrm{SIGReg}}$）。
  - $D$：$\mathrm{diag}(p)$（§2）对比 $A_\tau = (D+\tau I)^{-1/2}\ldots$ 中的度矩阵；另外 $D_S, D_T$ 为边缘分布。
  - $m$：锚点数对比均值 $m_S, m_T$ 对比 §2 中的模态指标 $m$。
  - $\tau$（谱正则项）对比 $\tau_0$（门控）。
  - $\epsilon$：双层岭回归对比熵正则 GW。
  - $k$：维度对比 "$k$-NN" 和 $k_{\mathrm{nuis}}$。
  $d$ 和 $\lambda$ 的冲突影响最大，因为它们位于门控和对齐的公式中。

#### 6. 动机中有些声明缺乏依据或表述宽泛
- "Unregularized Stiefel Procrustes ... assumes isotropic text covariance and sufficient anchors $m \gg d$." Procrustes 并不假设各向同性。它只是忽略了协方差。有一种更尖锐、更有用的动机：$W_\lambda$ 的极因子在正交 Procrustes（$S^\top T$ 的极分解，即 $\lambda\to\infty$ 极限）与白化 Procrustes（$\lambda\to 0$ 时）之间插值，因此 GCV 决定了在这条路径上的位置。这比现有措辞更好地解释了为什么不需要 "whitening toggle"。
- "On heterophilic graphs ..., alternating updates of encoder and predictor stall at the $P = 0$ saddle point." 没有证据、引用或消融。
- "8\% to 20\% of observed nodes become isolated" 和 "mean degree 1.7 to 3.1" 的给出没有附表。前者可能是对的，但应指向一张表，或指向带有各图数字的附录。
- "Evaluating text similarity only inside a $k = 128$ subspace also discards fine-grained lexical detail" 是合理的直觉，但被当作事实陈述，没有指向证据（例如 §4 中的跨图 PCA 比较）。
- "We resolve this marginal mismatch" 说得过头了。均匀节点 SIGReg 对反坍缩项正则化了一个均匀边缘分布，但不变性项仍使用按度数加权的 PPR 对，因此学到的几何并非理论中的均匀边缘算子。"Reduce" 或 "address" 更稳妥。§5 局限性（"the theory assumes whitened population encoders that share one marginal"）已经承认了这一点。

#### 7. 正文中有实现琐事，却缺少必要内容
方法一节把篇幅花在读者理解或复现方法并不需要的细节上，却遗漏了弱点 3 中的各项：
- "Because the integrand is even in $t$, quadrature over half-domain knots $t \ge 0$ halves compute with exact numerical equivalence." 这在附录 B 中重复出现。
- GCV 复杂度的句子 "$O(\min(m, d)^2 \max(m, d))$ ... scales to 4096-dimensional embeddings in seconds"。
应把两者都移到附录 B，将省出的篇幅用于 τ0 的协议、$k$、传播步骤和完整的 SIGReg-JEPA 损失。

"strictly" 一词（"estimated strictly on"、"strictly on observed anchors (zero validation or test leakage)"、"strictly on $E_{\mathrm{obs}}$"）在本节中被用作强调词 3 次，在别处还有许多次。在 §4.1 给出一次明确的泄漏声明就够了。

#### 8. 算法 1 把通用门控与 PGJ 专有步骤混在一起，并且遗漏了输出
- 图注为 "Platonic Graph Alignment (\method)"，但算法中包含了门控（阶段 3），而论文把它呈现为与分数无关。
- 阶段 3 没有给出 τ0 的网格或度量。
- 阶段 1 列出了三种编码器选项，却没有说明哪一种产生非恒等的 $P_S$。
- 没有 RETURN 或输出行。
- 冷启动步骤写道 "set $s_u \leftarrow \mathrm{normalize}(s_u - m_S)$ for observed candidates"。这一归一化也必须在阶段 3 校准*之前*以及计算以 $m_S$ 中心化的锚点之前进行，但算法的顺序把它放在校准之后。
- 不清楚校准矩是否在中心化并归一化后的嵌入上计算，而要使 z 分数与测试时的分数相匹配，它们必须如此。

#### 9. 融合与对齐之间的文本分数预处理不一致
融合的文本项使用 $\langle \bar{t}_u, \bar{t}_v\rangle$，其中 "$\bar{t}_u$ ... the $\ell_2$-normalized full-dimensional text embedding"，是未中心化的。对齐则先用 $m_T$ 对文本进行中心化。§4 "Cross-Graph Hub Transfer" 提到 "centered text cosine" 作为一个单独的变体。应说明文本余弦基线和融合的文本项是否经过中心化。在各向异性的编码器（FastText、RoBERTa）上，中心化会大幅改变余弦值，因此这会影响基线比较。

#### 10. 其他细节
- "$Q Q^\top = I_k$" 加上 "$Q$ is row-orthonormal: it is an isometry on its $k$-dimensional row space" 是正确且有用的。但 "project $W_{\lambda^\star}$ onto the Stiefel manifold" 应说明是哪一个 Stiefel 流形（$\mathrm{St}(k,d)$，即 $k\times d$ 行正交归一）。
- GCV 分子缺少标准形式中的 $1/m$。这对 argmin 无影响，但应补上或加以说明。
- 双层岭回归 $\tilde{P}(Z) = (\frac{1}{B} Z_u^\top Z_u + \epsilon I)^{-1} (\frac{1}{B} Z_u^\top Z_v)$ 解的是 $Z_u P \approx Z_v$（行约定），而损失作用的是 $P^\star(Z) z_u$（列约定）。对称化之后这无关紧要，但值得说一句，或明确定义 $Z_u, Z_v$（它们从未被定义）。
- "$\tau$ set to the mean positive observed degree"："positive" 应为 "nonzero"。
- §3.2 的标题 "Topology-Only Structural Encoders" 加上 "trained on $G_{\mathrm{obs}}$" 一句，对于未经训练的 Spectral-PPR 并不准确。应写成 "computed or trained"。
- 方法名称 "JEPA" 由理论来辩护，但部署的神经编码器是一个带 MSE 不变性项和 SIGReg 的嵌入表，在同配情形下没有预测器网络。用一句话说明这就是定理 1 的恒等预测器 JEPA，可以避免混淆。

### 优点（按重要性排序）

1. **核心规则简单且廉价。** 一个标量 τ0、闭式权重 $d_u/(d_u+\tau_0)$，以及清晰的回退（"When $d_u = 0$, $w(0) = 0$ falls back to calibrated text similarity"）。它易于陈述，易于应用到其他打分器（§4 对双塔、DEAL 和 LEAP 就是这样做的），并且方法引言明确指出，贡献在于规则而不是编码器。
2. **泄漏控制是明确的。** 在已观察对上校准，仅在已观察锚点上做 GCV，在验证节点上选 τ0，编码器在 $G_{\mathrm{obs}}$ 上构建而不使用文本或负样本。每个统计量都说明了使用什么数据。
3. **对齐步骤是闭式的且无需调参。** 以 GCV 选择 λ 的岭回归，然后做极投影，并明确给出了 GCV 公式。文中如实指出了其局限："GCV optimizes the prediction error of the pre-polar ridge map, so the quality of the final $Q$ is an empirical finding ..., not a whitening guarantee"，以及 "$Q$ is row-orthonormal: it is an isometry on its $k$-dimensional row space, not on the full text space"。
4. **方法一节内部有诚实的保留意见。** 例如 "This symmetrized batch ridge solution is a heuristic: it generally differs from the exact symmetry-constrained ridge minimizer"。对 ICML 审稿人而言，这是恰当的语气。
5. **选择尽可能与理论挂钩。** 均匀节点 SIGReg 的动机是 §2 所指出的边缘分布不匹配。带符号 / 按模长的模态选择和 $P_S$ 遵循定理 3。PPR 特征值变换 $\tilde\lambda = (1-\alpha)\lambda/(1-\alpha\lambda)$ 被明确给出。
6. **与神经编码器并列的免训练变体（Spectral-PPR）** 在方法内部提供了强而可复现的基线，并支持 §4 中的成本声明。
7. **算法 1 给出了可用的分阶段概览**（编码器 → 映射 → 校准 → 推理），包括 $\hat s_v$ 精确的中心化和归一化。


## 第 4 阶段评审：实验设置与主要结果

范围：`paper/main.tex` 中 `\section{Empirical Studies}` 下的 `\subsection{Experimental Setup}` 和 `\subsection{Main Results}`（第 238–263 行），以及表 1（`tables/tab1_main.tex`）和图 4（`figs/fig4_main_comparison`）。我阅读了论文其余部分以了解上下文，并对照表 1 核对了这两个小节中的每一个数字。

### 弱点（按重要性排序）

#### 1. 正文中的部分结果不在任何表中，且被省略的一行是一次失利
- "GraphSAGE-ColdStart collapses to 0.110 MRR on SBERT (and Text-kNN-Struct lags on sparse Cora at 0.289)"。这两个基线都出现在 Setup 的基线列表中（"Baselines include raw text cosine, Sup-MLP-Link …, GraphSAGE-ColdStart …, Text-kNN-Struct …"），但表 1 和其他任何表中都没有对应的列。读者无法核对这些数字。第二个说法也没有说明使用哪种编码器，也没有说明 Text-kNN-Struct "lags" 落后于什么。如果这是 Cora SBERT，那么 0.289 *高于* SIGReg 仅结构得分（0.284）和 Spectral-PPR 仅结构得分（0.255），"lags" 就会产生误导。要么把这两个基线加入表 1 或一张涵盖所有行的附录表，要么从基线列表中删去它们。
- "In the extended 20-pair sweep, run with the earlier aligner and also covering Platonic-Wiki-BERT on CiteSeer and PubMed, CiteSeer Platonic-Wiki-BERT is the sole configuration where Sup-MLP-Link edges ahead (0.224 versus 0.218)." 表 1 包含 WikiCS 和 Cora 的 Platonic-Wiki-BERT 行，但没有 CiteSeer 和 PubMed 的。被提到的那条被省略的行恰恰是唯一的失利。审稿人会把这视为选择性报告，即使正文承认了这一点。要么把四条 Platonic-Wiki-BERT 行全部放入表 1，要么全部移到附录表中。
- "its Mutual-10NN alignment drops to 0.074 to 0.168"：没有任何表给出该数值，也没有给出其他编码器的 Mutual-10NN 值作为比较。"Drops" 是相对于什么而言？
- "Fusion raises WikiCS LLM2Vec further to 0.564 MRR (0.962 ROC-AUC)"：Setup 说报告 MRR、Hits@10 和 ROC-AUC，但表 1 只显示 MRR。主表的 Hits@10 和 ROC-AUC 在论文中并未给出。

#### 2. 主表没有统计不确定性，且若干结论建立在噪声范围内的持平之上
- 表 1 写明 "3 seeds"，但没有给出标准差或区间。图 4(a) 没有误差棒，而 (b)、(c) 两个子图有。表 6 显示在相同划分上种子标准差约为 0.003–0.01 MRR。Main Results 中的许多结论依赖的差距比这还小：
  - "neural SIGReg-JEPA matches or exceeds Spectral-PPR … in fused MRR on 8 of 16 rows"。这 8 行中有几行是完全持平或仅差 0.001（Cora RoBERTa 0.416/0.416、CiteSeer RoBERTa 0.496/0.496、CiteSeer LLM2Vec 0.485/0.484）。8 这个计数是对的，但意义不大。
  - "It leads … in fused MRR on both BookHis rows (0.511 versus 0.503 …, 0.461 versus 0.450)"：没有给出不确定性。
  - 表 1 中的加粗标记区分了仅相差 0.001 的数值（CiteSeer LLM2Vec 0.485 对 0.484；Cora SBERT 0.402 对 0.401）。
- 相同的 SIGReg-JEPA 配置在表 1 和表 6 中的数字略有不同（Cora SBERT 融合 0.401 对 0.397，仅结构 0.284 对 0.287；CiteSeer SBERT 仅结构 0.322 对 0.310；WikiCS SBERT 0.432/0.458 对 0.428/0.456）。这说明重复运行的方差约为 0.004–0.012 MRR，大于表 1 中许多差距，而 Main Results 对此没有讨论。
- 建议：在表 1 中报告均值 ± 标准差（或 95% 置信区间），在图 4(a) 中加入误差棒，并在差距处于噪声范围内时把编码器比较表述为"相当"。

#### 3. 评估协议遗漏了审稿人需要的细节
- **候选池。** "ranked against 500 strictly filtered non-neighbor candidates"：正文没有说明候选从哪里来（仅 V_obs？所有节点？），按什么过滤（完整图的边，还是仅 E_obs 加测试边？），也没有说明候选是按边采样还是按查询节点采样。论文后面说负样本在观测节点上均匀采样（实际上如此，因为 LEAP 附录写道 "negatives … drawn from observed nodes only"）。均匀负样本多为低度数节点，因此依赖度数的得分会从流行度中获益。论文后面处理了这个问题（表 9、10、13），但 Setup 应当说明，并指出表 1 使用随机负样本。
- **评估哪些链接。** 表 1 只涵盖新节点到已有节点的链接。第 3 节还定义了新节点到新节点的得分。Setup 应说明测试到测试、测试到验证的边是否被丢弃，以及验证节点是否会作为候选出现。
- **边数上限。** "at most 3,000 new-to-existing test edges … per split"。对于 WikiCS（约 216k 条边）和 BookHis，这是一个很小的样本。均匀采样没有问题，但应说明 Cora 和 CiteSeer 实际有多少测试边，以及所有方法是否使用同一批采样边。根据表 1 的说明，匹配的文本余弦得分表明确实如此。
- **"matched 1:1 ROC-AUC"** 没有定义。每个正样本配一个随机负样本？与 MRR 候选使用相同的负样本？
- **结构编码器的调参。** 在 Setup 和附录 B 中，训练轮数因数据集而异（120/140/100），训练成本一段写道 "SIGReg-JEPA's settings were tuned earlier in development"。论文从未说明该调参使用的是验证集还是测试集 MRR。只有 τ0 被明确说明在验证集上选取。这是审稿人最可能提出的泄漏问题。请说明每一个调过的设置（轮数、k = 128、SIGReg 权重、α、τ 网格）都是在验证集上选取的，否则就承认并非如此。
- **逐行在测试集上选最优。** "The better fused score beats …" 以及图 4(a) 选择 "the strongest text encoder per graph" 都是依据测试结果选出获胜者。说明文字称每个变体单独也优于文本余弦，这限制了危害。但图 4(a) 的编码器选择并非 PubMed 上文本余弦的最优编码器（SBERT 0.382 > RoBERTa 0.377）。规则似乎是"最强的融合结果"，而这是在测试集上选的。请说明规则。

#### 4. 基线较弱，或来自另一次运行
- Sup-MLP-Link 未经调参（"fixed settings"，第 4.3 节也承认），并且在 Cora SBERT（0.326 对 0.341）、Cora RoBERTa、所有 CiteSeer 行和 PubMed SBERT 上得分*低于*文本余弦。一个有监督链接模型在自己所训练的文本上输给原始余弦，说明它调参不足。它的输入也没有描述：拼接的成对文本？Hadamard 积？在 3:1 负样本下，它可能只是学不会排序。因此融合得分 "beats … Sup-MLP-Link … on every row" 的说法分量不大。既然已有调好的双塔模型，表 1 可以用它替代 Sup-MLP 或与之并列，至少在运行过它的 7 行中如此。
- BadView-SSL（0.02–0.13 MRR）按主表的呈现方式是个稻草人。第 4.6 节表明差距来自匿名特征而非视图。表 1 仍然把它作为主要基线，引言也说 PGJ "beats … bad-view SSL on every row"。要么把它从主要比较中去掉，要么在表中把它标注为匿名特征编码器。
- "Sup-MLP and BadView-SSL come from an earlier run on the same splits; identical text cosine scores across the two runs confirm identical splits and negatives." 文本余弦得分一致能确认测试边和负样本相同，但不能确认其他一切（校准对、验证边）也一致。在主表中混用不同的运行是可复现性隐患。重新运行它们的成本很低。
- GraphSAGE-ColdStart：论文从未解释零边节点如何被嵌入（仅特征？自环？）。没有这一点，"collapses to 0.110" 就无法解读。
- DEAL、LEAP 和调好的双塔模型这些最强的基线没有出现在表 1 和图 4(a) 中。只读主表及其图的人得到的印象比论文自己的结论（"link-supervised structure scores higher … on the larger graphs"）乐观得多。图表指南说读者应能从关键图表中获得核心结论，而这里得到的是错误的结论。建议在表 1 中加入带门控的双塔和 DEAL 列，至少对 SBERT 行如此。

#### 5. 与数据不符的正文和图注
- 图 4 说明 (a)："structure alone trails text cosine on the sparse citation graphs"。PubMed 是引文图，而在面板 (a) 中，PubMed RoBERTa 仅结构得分（0.391）*高于*文本余弦（0.377）。应改为 "on Cora and CiteSeer"。
- 表 1 说明："structure-only scores trail text cosine on every public Cora and CiteSeer row and on PubMed SBERT"。Spectral-PPR 仅结构在 PubMed RoBERTa 上也落后于文本（0.338 对 0.377）。请补上，或改为 "SIGReg-JEPA structure-only"。
- "On dense WikiCS, structure alone already beats both text cosine and Sup-MLP-Link"。这对 WikiCS Platonic-Wiki-BERT 行并不成立：SIGReg 仅结构 0.150 < Sup-MLP 0.208。应限定为四个公开编码器。
- 图 4 说明 (b)："so the gain comes from the fusion rule"。双塔模型在相同门控下与 SIGReg-JEPA 表现相当，并不能说明增益来自规则，只说明结构来源可以替换。增益来自规则的证据是固定权重消融（表 10），而该图并未展示。请改写，或在面板 (b) 中展示门控对固定 w。
- 图 4 说明 (b)："comes within 0.014 MRR … on the three Cora and CiteSeer configurations"。对照表 6 的 SIGReg 数字，最大差距为 0.013（0.397 对 0.384）。对照表 1 中同一配置的数字则为 0.017（0.401 对 0.384）。两张表给出同一配置的不同数字，因此一个结论用哪张表会决定它是否成立。请说明每个结论使用哪张表。

#### 6. 组织结构与冗余
- Main Results 只有四个简短段落。其第一段几乎逐字重复表 1 的说明（"The better fused score beats text cosine, Sup-MLP-Link and BadView-SSL on every row"）。表 1 的说明约 120 词，已经完成了该小节的任务。请缩短其中之一。
- 图 4 位于 Main Results 中，但面板 (b) 和 (c) 在第 4.3 和 4.8 节讨论。读者在看到设置之前就遇到了双塔和异配图结果。要么拆分该图，要么移动它。
- Setup 提到了异配数据集和 "100 on WebKB" 个负样本，但没有说明 Amazon-ratings 和 Roman-empire 使用多少负样本，也没有说明它们的划分和种子（WebKB 上的 5 个种子只出现在附录和图 4 说明中）。
- Setup 列出了文本编码器，但没有说明各图的编码器集合为何不同（PubMed 和 BookHis 没有 OpenAI emb-3，Cora 和 BookHis 没有 LLM2Vec）。大概是 wang2025generalization 发布的嵌入只覆盖部分编码器。请用一句话说明，因为 "16 configurations" 是一个标题级数字。
- "LLM2Vec … (4096-dim primary encoder)" 被称为 "primary"，但门控消融、度数分析和之后的大多数表都使用 SBERT。请二选一。
- 小的不一致：Cora 写 "5,278 undirected edges"，BookHis 写 "179,287 undirected edges"，其他则只写 "edges"。"Mean observed degree 25.1" 只给出了 WikiCS 的。
- Platonic-Wiki-BERT 一段说它 "tests Theorem 1 under deliberate view-kernel mismatch"。但这些行使用的是*较早的*对齐器（匕首标记），因此把不匹配与对齐器混淆在一起。其句子 "Trained to match short Wikipedia sentences against visual photographs" 是对该编码器训练的非正式描述。请对照所引用的发布版本核实。

#### 7. 审稿人会问而这些小节没有回答的问题
- 结果对 k = 128、500 个负样本以及 70/15/15 的划分比例有多敏感？
- 每个图上在验证集选出的 τ0 的分布如何？跨种子是否稳定？第 4.3 节指出对 LEAP 和 arXiv 它常常触及网格上限 20，但 Setup 从未展示 PGJ 自己的选择。
- 为什么在单次运行只需数秒的图上只用 3 个种子（表 7）？更多种子成本很低，并能解决弱点 2 中的持平问题。
- "strict zero-edge" 在测试时是否也适用于验证节点？在为测试节点打分之前，验证节点的边是否会被加回？

### 优点（按重要性排序）

1. **泄漏控制明确，设计上是合理的。** 在结构编码、GCV 对齐和校准之前，所有与验证/测试相关的边都被移除。GCV 只在已观测的锚点上运行。τ0 是唯一在验证集上选取的融合设置。表 1 说明跨运行相同的文本余弦得分可确认划分和负样本相同，这是一个很好的合理性检查。
2. **我核对过的数字都吻合。** "14 of 16"（仅结构）和 "8 of 16"（融合）这两个计数、"all five PubMed and BookHis configurations"、BookHis 的融合配对、"0.369 and 0.307 versus 0.461"，以及说明中的 "smallest margin 0.045, CiteSeer SBERT" 都与表 1 一致。每个融合变体在每一行上都优于文本余弦，因此核心结论不依赖于挑选较好的变体。
3. **如实说明仅结构何时失效。** Main Results 和表 1 说明清楚指出，在 Cora 和 CiteSeer 上仅结构落后于文本余弦，增益来自融合。紧挨着主要结果展示的图 4(b) 在 7 行中的 4 行上把有监督的塔置于 PGJ 之上。这种坦率并不多见，有助于增强可信度。
4. **覆盖面广。** 五个 TAG，从稀疏（度数 1.7–3.1）到稠密（25.1），规模最多约 42k 个节点；五个冻结编码器，从 RoBERTa 到 4096 维 LLM2Vec；Setup 中还列出了异配图和负对照图。
5. **刻意的负对照。** 把 Platonic-Wiki-BERT 用作视图不匹配的编码器是个好主意，使实验与定理 1 联系起来，不过与较早对齐器的混淆削弱了它（弱点 6）。
6. **图 4 清晰。** 使用无衬线字体且大小可读，各面板颜色一致（文本余弦为灰色，SIGReg 为紫色），y 轴从零开始，(b) 和 (c) 有误差棒。面板标题说明了每个面板回答的问题。
7. **两种结构编码器**（训练的 SIGReg-JEPA 和无需训练的 Spectral-PPR）在每一行上都做了比较，因此结论不依赖于某一个编码器。


## 第 4 阶段小节评审："The Gate across Structural Scores"（Sec. `sec:two_tower`）

范围：main.tex 第 265–306 行（双塔段落、"Is the degree gate needed?"、"Where the gate's gain comes from."、"Comparison with DEAL."、"Comparison with LEAP."、"Chronological arrival on ogbn-arxiv."、"Training cost."）以及表 tab6、tab7、tab10、tab12、tab13、tab14、tab15。我阅读了整篇论文以了解上下文，并对照表格核对了正文中约 70 个数字。除 W4 和 W9 下列出的条目外，正文与表格一致。

规模：正文约 2,200 词，共 13 段，另有 7 张表（其中 5 张为 `table*`）。仅这一个小节就约占主体部分实验的三分之一。

---

### 弱点（按重要性排序）

#### W1. 各方法的超参数网格并不相同，且有几处选择落在网格边缘。这影响了承载主要结论的比较。

- **PGJ 在 arXiv 上的 τ0 网格是在出现一个测试结果之后才放宽的，并非对每个方法都放宽。** "Chronological arrival" 段落："\method's gate does not beat a constant weight with degree-matched negatives ($-0.003$ for SIGReg-JEPA, $-0.020$ for Spectral-PPR), so here we widen the grid to 500"。按字面理解，是测试集上的失败触发了这一更改。验证集选到网格边缘（每个种子都是 τ0 = 20）是放宽网格的正当理由，但句子应当给出这一理由，并且同一规则应处处适用。而实际并非如此：
  - LEAP 在 arXiv 上使用 `gate_wide`。
  - DEAL 在 arXiv 上保持 [0.1, 20]，尽管 "DEAL chooses 20 on every seed"（tab15 说明）。
  - 双塔模型也保持 [0.1, 20]，且论文没有报告它选了哪个 τ0。因此 "for the two-tower model it no longer beats a constant weight (0.584 versus 0.586)" 这一发现来自窄网格。
  - arXiv 上的比较 "DEAL with the gate (0.685, 0.642) both beat gated \method" 和 "the gate … helps DEAL" 都混用了不同网格。
- **PGJ 自己的 τ0 在随机划分上很可能也触及网格边缘。** 附录网格为 {0.1, 0.5, 1.5, 3, 8, 20}。正文说门控在度数 1 处的权重 "between 0.05 and 0.11"。1/(1+20) = 0.048 四舍五入为 0.05，1/(1+8) = 0.11。因此在随机划分上，某些配置也选择了 τ0 = 20，即边缘值。论文从未按图和方法报告所选的 τ0。核心表 tab10 使用的是窄网格。请报告所选 τ0 的值，并要么用 [0.1, 500] 重新运行 tab10 和 tab6，要么说明触及了边缘。
- **基线的训练长度上限被触及。**
  - DEAL："DEAL's selected training length was the longest in the grid on most splits"（tab12 说明）。DEAL 训练耗时 6 到 58 秒（tab7），因此扩展它的网格成本很低，而论文没有说明为何保持原样。
  - LEAP：在 tab7 中，PubMed 上 "LEAP epochs trained" 对每个划分都是 10,000，WikiCS 和 BookHis 上最高也是 10,000。LEAP 在其最佳检查点之后 1,000 轮停止，因此它并未收敛。
  - 两处说明都承认这些数字 "may understate" 基线。摘要仍然不带这一限定地写道 "\method beats … LEAP on all five graphs"。
- **从未给出的网格。** 论文从未给出固定权重 w 或先验权重 β 的网格，也未给出双塔的 8 组设置。只有 w 的网格至少与 τ0 一样细（6 个值）时，"Gate vs. best constant weight" 才算公平。有两个迹象表明 w 的网格可能较粗或不含 w = 1：
  - 在 CiteSeer 上 "DEAL + fixed w" 低于单独的 DEAL（0.458 对 0.471）。
  - 在 WikiCS SBERT 上，双塔的 "Fused (fixed w)" 低于单独的塔（0.438 对 0.440）。

#### W2. arXiv 上的结果对核心结论的削弱比正文承认的更大，那里的收尾比较是一种补救。

- **在 arXiv 上，一旦允许加入流行度项，门控的优势就消失了。**
  - "A constant weight plus the prior beats the gate on every candidate set but exact-degree"。
  - "Text cosine plus a $\log(1+d_u)$ prior alone"（完全没有结构）在随机负样本下优于两个带门控的 PGJ 变体（0.675 对 0.658 和 0.603），在全排序下也是如此（0.119 对 0.105 和 0.088；tab15）。
  - 在全排序（最现实的协议）下，甚至门控 + 先验也输给固定 w + 先验（0.109 对 0.120；0.114 对 0.119）。
- **该模式与随机划分一致。** 在 tab10 中，固定权重加先验在稠密图上与门控持平或优于门控：随机负样本下的 WikiCS 和 BookHis、全排序下 WikiCS 上的 Spectral-PPR（tab13），以及 4 个匹配 "ties" 中固定 + 先验数值更高的 3 个。因此，门控相对于感知流行度的常数权重的优势集中在随机划分下的稀疏图上。该小节和结论都没有明说这一点。结论写道 "the gate still beats one constant weight"，而这只在对比不含先验的常数权重时才成立。
- **在 arXiv 上，门控对 4 个打分器中的 2 个有帮助（使用放宽网格的 PGJ 和 DEAL），对双塔和 LEAP 没有帮助。** 引言中的第二个 "main finding"，即门控可迁移到其他打分器，只建立在随机划分之上。摘要写了 "On random node splits"，但引言的 "Second, …" 没有。
- **补救性的句子。** "Chronological" 第 3 段："though not \method with the gate and the prior, which the baselines were not given."这一比较在构造上就是单方面的。差距也很小：
  - 随机：0.689 对 DEAL + 门控 0.685（+0.004）；
  - 匹配：Spectral + 门控 + 先验 0.661 对 LEAP + 固定 w 0.661（持平）。
  要么也给基线加上先验，要么删掉这一从句。
- **方法本身的定义在各节之间变化。** 在 tab10 中，门控 + 先验在 20 个单元格中的 18 个里是最佳条目，但正文却决定 "so we keep the prior-free gate"。它用 WikiCS 的增益（随机 0.466 → 0.506，匹配 0.599 → 0.602）来为此辩护，却略过了 BookHis 的增益：Spectral-PPR 随机 +0.045（0.450 → 0.495），匹配 +0.011。随后在 arXiv 上，论文又把门控 + 先验报告为 "\method's best scores"。论文应选定方法的一个定义并贯穿始终。

#### W3. 本小节的分析与论文的动机和标题相矛盾，而论文没有调和二者。

- **动机。** 标题 "How Much to Trust Topology"、引言（"what its neighborhood says is more reliable the more edges it has"）和第 3.1 节（"low-degree nodes carry higher structural variance"）都把门控的动机说成是度量每个节点结构的可靠程度。
- **分析。** 随后该小节得出结论："We therefore read $w(d_u)$ as a degree-dependent calibration of structure against text across candidates, not as an estimate of how reliable each node's structure is." 证据支持这一解读：
  - 精确度数候选大多持平（10 个中的 7 个）；
  - 在一个桶内最能区分正样本的权重几乎是平的（0.21–0.46 → 0.40–0.57），而门控是陡峭的（0.05–0.11 → 0.71–0.90）。
- **双塔是一个文本模型。** 它对已有节点的得分来自该节点的文本而不是拓扑，然而门控在每一行上都改进了它。所以即使没有拓扑可以 "trust"，门控也有帮助。该小节标题和引言仍然称之为 "structural score"（"carries over to another scorer"）。这一发现是校准解读的最佳证据，论文应当明确说出来。它表明门控的作用是对任何以边训练的得分做依赖度数的重新加权或流行度调整。
- **随后的表述框架。** 标题、摘要和引言应把门控表述为跨度数的校准，而不是对拓扑信任程度的度量。否则审稿人会指出论文自己的机制分析与其标题相矛盾。

#### W4. 统计报告不均衡，重复运行的噪声与所声称的差距相当。

- **Tab10 对边重采样，tab13 对查询重采样。** Tab10 的 "95% paired bootstrap interval over test edges" 对边重采样。共享同一个新节点的边是相关的，因此这会低估方差。Tab13、tab14 和 tab15 则对整个查询重采样。Tab10 承载着 "excludes zero in all 20 cases" 这一核心结论，因此应使用查询级自助法。
- **Tab6（双塔）没有标准差或区间。** 正文仍说 "within one to two seed standard deviations"，引言也声称门控 "on all seven configurations" 改进了塔，却没有检验。最小的差距是 CiteSeer SBERT，0.478 对 0.471。
- **重复运行的漂移。**
  - Tab6 重新运行了 SIGReg-JEPA。其数字与 tab1 相比，仅结构最多相差 0.012（CiteSeer SBERT 0.310 对 0.322），融合最多相差 0.004（Cora 0.397 对 0.401）。
  - 正文写道 "Fused SIGReg-JEPA stays ahead on Cora and CiteSeer by 0.005 to 0.014"。这些差距不大于漂移，因此该比较是持平，正文应当如此称呼。
- **一个单元格，三个值。** CiteSeer SBERT 随机负样本下 Spectral-PPR 的融合 MRR 在 tab1、tab6 和 tab10 中是 0.483，在 tab12 中是 0.478，在 tab14 中是 0.482。匹配单元格在 tab10 和 tab14 中是 0.667，在 tab12 中是 0.665。DEAL 段落中的 "Spectral-PPR ties it on CiteSeer" 依赖的是 0.478 这个值。若用 0.483，差距将是 0.012，与论文算作胜利的其他差距大小相当。请使各副本保持一致，或解释差异。
- **只用 SBERT。** 门控消融（tab10 和 tab13）只使用 SBERT。双塔比较是唯一使用第二种编码器的。

#### W5. 该小节很长，顺序难以跟随，且有冗余。

- **顺序。** 该小节以有监督基线（双塔）的比较开头，然后才是承载主要结论的消融。消融不得不先解释自己："The two-tower comparison shows that the gate carries over …, but not what it adds"。更清晰的顺序：
  1. 门控是否必要（tab10）。
  2. 为什么（tab13）。
  3. 是否可迁移到其他打分器（双塔、DEAL、LEAP）。考虑把 tab6、tab12 和 tab14 合并为一张表，列为 {alone, + fixed w, + gate}。
  4. 按时间顺序的划分（tab15）。
- **"Training cost" 不属于这里。** 它讲的是 PGJ 的效率，而不是门控。请把它移到单独的简短小节，或把表放入附录并保留一句话。
- **位置不当和重复的内容。**
  - 句子 "A fixed weight with the popularity prior ties the gate on BookHis … beats it for Spectral-PPR on WikiCS (by 0.007)" 位于 "score distributions agree" 段落中。它属于全排序或先验的讨论。
  - "per-degree logistic" 对照既出现在此处（tab13），也出现在第 4.4 节（"A logistic regression on the two calibrated scores per degree bucket"）。两处分别报告，对适用范围的结论还不同。
- **重复。**
  - "within 0.014 MRR" 出现在图 4 说明、tab6 说明、相关工作、局限性和结论中。
  - Tab10 和 tab13 的说明几乎逐字复述了正文的结论（"The gate beats a fixed weight on all 20 …"；"Most of its gain is in ranking existing nodes of different degrees against each other"）。
- **段落长度。** "Is the degree gate needed?"（272 词）和 "Comparison with DEAL."（258 词）各自提出 4 或 5 个独立的论点，应当拆分。DEAL 段落涵盖 PGJ 对 DEAL、DEAL + 门控对 DEAL、门控对常数，以及 DEAL + 门控对 PGJ。这违反了指南规则 S.1，即一段一个论点。
- **Tab15 难以阅读。** 它有 17 行，混用不同网格，并用 "--" 留空单元格。按打分器对行分组，并把 fixed / gate / + prior 作为列，会使比较易于阅读。

#### W6. 正文中的若干数字没有出现在任何表或图中。

- "the share of existing nodes with 16 or more observed edges is never more than 0.3 percentage points above their share among the true neighbors (for example, 2.1% versus 8.9% on Cora and 85.9% versus 85.6% on WikiCS)"。
- "rises only from between 0.21 and 0.46 at degree 1 to between 0.40 and 0.57 at degree 16 or more, while the gate's weight rises from between 0.05 and 0.11 to between 0.71 and 0.90"。
  - "16 or more" 桶中门控的权重必定是该桶内的平均值。没有任何单个 τ0 能同时给出 d = 1 处的 0.05–0.11 和 d = 16 处的 0.90，所以正文应说明这是桶均值。
  - 权重的比较可以做成一张很好的小图：逐桶 LDA 权重和门控的权重对度数的曲线。它是 "cross-degree calibration" 这一发现最清晰的图示。
- "69.3 versus 93.3 on WikiCS"（匹配负样本与正样本的平均度数）。
- 请把这些放入附录表，以便审稿人核对。

#### W7. 关于基线的某些结论弱于数据，而另一些强于数据。

- **弱于数据。** DEAL 段落结尾："a structure embedding trained with link supervision is a stronger input to it than \method's label-free structure on the larger graphs"。但该段自己的计数是 "DEAL with the gate beats both \method variants in 17 of 20 … and ties in the other 3"，其中包括 Cora 和 CiteSeer（CiteSeer 随机：0.504 对 0.483 和 0.478）。限定为 "on the larger graphs" 低估了结果。摘要（"Link-supervised structure scores higher there"）和相关工作（"DEAL beats \method on the two densest graphs"）同样如此，后者只提到了不带门控的 DEAL。
- **强于数据。**
  - 双塔段落："Most of \method's gain over text-only baselines therefore comes from degree-adaptive fusion"。Tab6 表明结构来源可以替换为另一种；把增益归因于门控的是 tab10。"therefore" 应指向 tab10。
  - 图 4(b) 的说明写道 "so the gain comes from the fusion rule"。这有同样的问题。

#### W8. LEAP 基线依赖一个经过修改的重新实现，论文没有给出该重新实现忠实于原作的检验。

- LEAP 在稀疏图上的得分远低于文本余弦（CiteSeer 0.171 对 0.438；Cora 0.206 对 0.341）。
- 该移植训练了连接器（发布的代码中该连接器未经训练），并改变了负样本的采样方式。
- 没有任何实验表明该移植在 LEAP 自己的设置下能复现 LEAP 已发表的数字。
- 摘要中的 "beats … LEAP on all five graphs" 和 "43 to 59 times faster than LEAP" 的说法（一个不使用 PyTorch Geometric、每 25 轮运行一次验证检查的重新实现）都依赖这一移植。
- 关于门控为何对 LEAP 失效，论文写道 "we have not established what separates them"。有一个显而易见的假设可以检验：LEAP 把新节点连接到高 PageRank 的锚点，因此其得分可能已经包含度数，于是门控把度数计了两次。请对双塔、DEAL、LEAP 和 PGJ，计算各打分器 z 分数输出与 log(1 + d_u) 的相关性。

#### W9. 较小的问题

- **舍入不一致。** 正文中引用的一些差值与舍入后的表格条目之差相差 0.001：
  - "0.005 to 0.014"：tab6 中最大的差为 0.013；
  - "0.013 to 0.031"：CiteSeer SIGReg 为 0.012；
  - "0.016 to 0.046"：BookHis Spectral 的差为 0.045；
  - "by 0.015 to 0.047"：匹配的 BookHis 差为 0.014；
  - "+0.058 random"：0.658 − 0.601 = 0.057。
  这些很可能来自未舍入的值，但读者是根据表格计算的。请引用舍入后条目的差值，或加一条脚注。
- **Tab10 说明中含糊的 "it"。** "adding the same prior to the gate beats it in 18 of 20"。"It" 本意是 "the fixed weight with the prior"，但这句话也可以读作 "the gate"。
- **"Best constant mixing weight"。** 摘要和引言使用了这一措辞。该权重是在验证集上选的，而不是测试集上的最优。请写作 "a validation-tuned constant weight"。
- **固定 w + 先验有两个调参参数（w 和 β），而门控只有一个。** 读者可能会问，门控 + 先验一行是否是在相同的调参预算下比较的。
- **精确度数的覆盖范围。** 精确度数测试只覆盖有 100 个同度数候选的那些边（WikiCS 上 12%，BookHis 上 44%）。该子集的度数低于其余部分，因此 "ties with exact-degree, wins with random" 的比较把候选集的变化与边总体的变化混在了一起。请在同一批被覆盖的边上，报告随机负样本下门控减固定的差值。
- **训练成本比较不均衡。**
  - PGJ 的耗时包含选择 τ0，但双塔的耗时不包括选择其融合权重。
  - SIGReg-JEPA 的设置 "were tuned earlier in development"，因此没有计时的搜索。论文对此是坦诚的。
  - "Spectral-PPR … comes within 0.009 MRR of the degree-fused tower or exceeds it" 把 SBERT 上的失利与 LLM2Vec 上的胜利合并成了一个说法。

---

### 审稿人接下来会问的问题

1. 在每个图、编码器和打分器上选择的 τ0 是多少？当 τ0 ∈ [0.1, 500] 时 tab10 会改变吗？在 arXiv 上对每个打分器使用同一网格。
2. 固定权重 w 和 β 的网格是什么？固定 w 的网格是否包含 w = 0 和 w = 1？
3. 能否用查询级自助法重做 tab10，并让 tab6 显示标准差或区间？
4. 为什么门控能帮助纯文本的双塔？每个打分器与 log 度数的相关性是否能预测门控是否有帮助（并解释 LEAP）？
5. 在第二个按时间顺序或时序的数据集上会怎样？只有一个 arXiv 划分，论文无法判断该结果是否特定于 arXiv。
6. 既然门控的价值被描述为校准，那么像 w = σ(a + b·log(1 + d)) 这样的双参数依赖度数的基线与单参数门控相比如何？
7. 能否对照 LEAP 已发表的设置检验 LEAP 的移植？
8. 扩展 DEAL 的轮数网格、让 LEAP 收敛之后会怎样？

---

### 优点（按重要性排序）

1. **消融控制良好。** Tab10 固定校准后的得分、校准、验证边和候选，只改变融合规则。它测试了随机负样本和度数匹配负样本，包含显式的流行度先验和仅度数排序器，并检查门控行与 tab1 的复现误差在 0.004 以内。对于融合规则很重要这一论断，这是正确的实验。
2. **机制分析是真实且稳妥的。** Tab13 加入了全排序、精确度数候选、检验门控不会让枢纽节点充斥列表顶部的检查，以及更灵活的逐度数逻辑回归。由此论文把自己的叙述修正为 "cross-degree calibration, not per-node reliability"。很少有论文如此直接地检验自己的动机直觉，并接受一个不那么讨喜的解读。
3. **论文报告了它的负面结果。** 它报告了门控对 LEAP 失效（"the gate is not a general-purpose fusion rule … we have not established what separates them"）、调好的双塔优于 PGJ、带门控的 DEAL 在 20 个中有 17 个胜过 PGJ，以及 arXiv 上的结果。它还包含明确的免责声明 "We do not claim that the JEPA structural encoder outperforms supervised link learning"，并把这些结果带入摘要和局限性。
4. **基线很强，并且在相同的划分上调过参。** 它们包括调好的双塔（损失、宽度、学习率和停止轮数在验证集上选取）、DEAL，以及 LEAP（移植的每处改动都已列出，包括发布代码中连接器未训练的缺陷）。每个基线还都获得了常数权重和门控两种文本融合，这是检验门控是否可迁移的公平方式。
5. **论文加入了按时间顺序的划分**，把评估拓宽到随机节点划分之外，尽管结果并不理想。
6. **候选协议相互补充：** 随机、度数匹配、精确度数和全排序。论文还指出了度数匹配不完整之处（"69.3 versus 93.3 on WikiCS"）。
7. **成本部分严谨而坦诚：** 带标准差的墙钟时间、单设置和完整搜索的耗时、参数量，以及承认 "label-free training as such is not cheaper than link-supervised training on the largest graph."
8. **正文与表格高度一致。** 除 W4 和 W9 中的条目外，我核对过的正文中的每个数字都与表格吻合。


## 第 4 阶段评审："The Gate across Structural Scores" 之后的 Empirical Studies

范围：§"Where Structure Helps: Degree Breakdown"（表 8、9）、§"Choosing a Text Encoder without Labels"（图 1）、§"Capacity Versus View Control"（表 4）、§"Few-Shot Anchor Scaling"（图 3）、§"Heterophilic Graphs"（表 2、11）、§"Cross-Graph Hub Transfer"（表 3）。我对照 `.tex` 表格重新计算了正文中引用的数字。

### 弱点（按重要性排序）

#### 1. 六个小节中有五个没有检验论文的主要结论，其中几个仍在运行较早的流程或完全没有门控
标题、摘要和图 0 把度数门控呈现为 "the paper's main contribution"。在所评审的小节中，只有 *Degree Breakdown* 检验了门控。
- *Choosing a Text Encoder*："run with the earlier aligner"（图 1 说明和正文），并且它使用的是**仅结构** MRR，而不是实际部署的融合得分。
- *Capacity Versus View Control*：仅结构，两个图，480 步的预算（见 W4）。
- *Few-Shot Anchor Scaling*："uses a simpler low-anchor aligner instead of GCV-Ridge-Polar"，仅结构，没有门控。
- *Cross-Graph Hub Transfer*：新节点到新节点的链接，$k=64$，没有门控。它以 "We do not use cross-graph transfer in \method's scores." 结尾。
- *Heterophilic Graphs*：比较了融合与仅结构得分，但从未问过在那里门控是否优于常数权重。

审稿人会把这些视为早期框架（把 Platonic 对齐作为贡献）的遗留。它们占据约 1.5 栏外加 3 张表和 2 幅图。**建议：** 把 *Degree Breakdown* 保留在正文中，并与 "Where the gate's gain comes from" 合并（W2）。把 *Heterophilic Graphs* 缩短为一段。把对齐律、容量/视图、锚点缩放和跨图部分移到附录 "Analyses of the label-free structural score"。把腾出的篇幅用于门控的证据（表 10、13–15）。

#### 2. 与门控一节的顺序与冗余
- 门控一节（§sec:two_tower）已经使用了度数匹配负样本，并写道 "ranking by degree alone reaches only 0.043 to 0.095 MRR"。该数字来自表 9，而表 9 要到后面的 *Degree Breakdown* 才出现。读者在度数匹配负样本被定义之前就遇到了它。
- 同一个实验以不同的表述出现了两次。*Degree Breakdown* 写道："A logistic regression on the two calibrated scores per degree bucket, fit on validation edges, changes overall MRR by $-0.019$ to $+0.014$…"。门控一节写道："A more flexible fusion that fits a separate logistic regression in each of six degree buckets on validation does not beat the one-parameter gate under full ranking"。在不同位置对近乎相同的对照给出两种描述，会引发它们是否为同一次运行的疑问。
- *Degree Breakdown* 中的混合解释 "so one ranking compares differently mixed scores"，与门控一节的 "cross-degree calibration … not a better weight among nodes of one degree" 是同一个发现。这两段应合为一个论证。
- 匹配不完整的说明出现了两次：门控一节中的 "Degree matching is also incomplete at the top … 69.3 versus 93.3 on WikiCS"，以及这里的 "On Cora and CiteSeer too few observed nodes have degree close to the largest hubs"。

**建议：** 把 *Degree Breakdown*（表 8–9）放在主要结果之后或门控消融之前，在那里一次性定义度数匹配负样本，并合并两个逻辑回归对照。

#### 3. 跨图迁移：引言称其为正面结果，该节称其为负面结果，而 "retention" 说明不了什么
- 引言写道："one orthogonal map transfers zero-shot across disjoint graphs with up to 98.7\% retention"。该节写道："simpler baselines make this a negative result. Raw target text cosine beats $Q_{\mathrm{src}}$ on all six pairs"。引言的表述应改为与之一致。
- 保留率（$Q_{src}/Q_{tgt}$）在此没有信息量。一个**随机**的 64 维子空间几乎与 $Q_{src}$ 持平或更好：Cora→WikiCS 随机 0.172 对 $Q_{src}$ 0.171，Cora→CiteSeer 随机 0.368 对 0.409。作为 99% 标题配对的 Cora→CiteSeer，$Q_{src}$ 为 0.409，而源文本 PCA 为 0.408。如果要报告保留率，就应当相对于随机或 PCA 来报告。
- 标题 "Cross-Graph **Hub** Transfer" 不贴切：该节没有任何内容与枢纽有关，且链接是新节点到新节点。
- 小问题："$Q_{\mathrm{tgt}}$ on five (by 0.031 to 0.053 …)"。根据表 3 重新计算，最小的差距为 0.030（Cora→CiteSeer OpenAI，0.470 − 0.440）。这可能是未舍入值的舍入造成的。类似地，"below them by 0.038 from WikiCS to Cora" 在表中为 0.039（0.337 − 0.298）。

#### 4. 容量/视图对照的预算远低于主模型，因此其结论弱于所述
- 表 4 中最佳的良好视图单元格在 WikiCS SBERT 上达到 0.291 MRR。主要的 SIGReg-JEPA 仅结构得分为 0.432（表 1）。在 Cora 上是 0.254 对 0.284。所以 "reproduces the full SIGReg-JEPA trainer (0.254 versus 0.255 MRR on Cora, 0.291 versus 0.299 on WikiCS)" 指的是某次其他的参考运行。
  - 0.255 等于表 1 中 **Spectral-PPR** 的 Cora SBERT 值，而不是 SIGReg-JEPA 的 0.284。
  - 0.299 与表 1 中任何条目都不吻合。
  - 该节应说明 "full SIGReg-JEPA trainer" 指的是哪一次运行，并承认每个单元格在 WikiCS 上都比部署的编码器低约三分之一。
- 正文自己也说结果可能翻转："the view effect was sensitive to the initialization scale (with std 0.5, EmbGCN + BadView led EmbGCN + GoodView on WikiCS, 0.275 versus 0.221)"。两个图、一个设置、一个超参数下符号翻转，老实的解读是"无定论"。该节的措辞 "view design shows no consistent effect" 和引言的 "view design alone has no consistent effect on real graphs" 可以接受。但结论中的 "the empirical case for good views over bad views on real graphs remains open" 才是恰当的层次，引言应与之一致。
- "in repeated runs these cells varied by about 0.01 MRR"：含糊。是哪些运行，多少次？
- 连带影响：该节表明表 1 中的 BadView-SSL 主要是一个匿名特征基线（"most of the gap … reflects anonymous inputs rather than view design"）。然而摘要/引言仍把 "\method beats … bad-view SSL on every row" 当作一项结果来宣称。审稿人会称该基线是稻草人，而本节正好提供了这一论据。要么把它从标题性结论中去掉，要么在表 1 中用 EmbGCN + BadView 替换它。

#### 5. 异配图一节：不匹配的比较、各表之间不一致的数字，以及未陈述的 ROC-AUC 结果
- **新的融合对旧的仅结构。** "lifts five-seed MRR by 39\% to 69\% over the earlier pipeline's structure-only scores" 把融合得分与仅结构得分作比较。正文承认了这一点（"This comparison changes alignment and scoring together"）。即便如此，39–69% 这个数字仍然位于段落、表 2 说明和引言的开头，而同口径的 19–34% 却被放在次要位置。请把同口径的数字放在前面。百分比本身重新计算无误。
- **同一配置在不同表中得到不同的数字。** Signed + $P_S$ 融合在表 2 中是 0.304 / 0.232 / 0.322，而在表 11 中是 0.306 / 0.226 / 0.322。仅结构在表 5 中是 0.263 / 0.198 / 0.255，而在表 11 中是 0.263 / 0.195 / 0.249。正文在同一段中引用了两组数字（"reaching … 0.232 on Cornell" 和 "0.189 to 0.226 on Cornell"）。请使用同一次运行，或解释为何不同。
- **与叙述相悖的 ROC-AUC 结果没有被提及。** 在 Cornell 上，文本余弦的 ROC-AUC 是所有方法中最好的（0.871 ± 0.185，表 2 中加粗）。然而正文说该流程 "recovering Cornell ROC-AUC to 0.819"。在 Wisconsin 上，较早的仅结构得分的 ROC-AUC（0.758）高于当前的融合得分（0.739）。两者都应当说明。
- **方差与样本量。** WebKB 图约有 180–250 个节点，使用 100 个负样本，在约 0.2–0.3 的均值上标准差为 ±0.08–0.11 MRR。Wisconsin 上有符号对无符号，0.306 ± 0.107 对 0.249 ± 0.073，完全处于一个标准差之内。"11 of 15 seed-level comparisons" 是一个诚实的好统计量，但 "raises fused MRR … on all three graphs" 读起来比 11/15 所能支持的更强。请给出每个种子的测试边数。
- **缺少基线。** 仅有的基线是文本余弦和作者较早的流程。异配图上没有 Sup-MLP、双塔、DEAL 或 LEAP，也没有门控对常数的消融。审稿人会问，链接监督的结构在这里是否也像在同配图上那样获胜。
- **Amazon-ratings。** "raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)" 与表 5 不符，表 5 给出未白化 Stiefel 的 Amazon = **0.169**（那将是 42.6%）。另外，"reaches the ROC-AUC of manual FastText whitening (0.815 structure-only versus 0.814 for manual whitening with fusion)" 把仅结构与融合作了比较。融合 MRR 低于较早的手动白化流程（0.275 对 0.293）。这一点已有说明，很好，但这意味着在 Amazon MRR 上较早的流程优于当前流程。
- "evaluates Theorem~\ref{thm:heterophily} on four real heterophilic graphs"：Amazon 使用不带有符号算子的 PPR，因此它检验的是对齐器，而不是定理 3。
- Roman-empire 在 Setup 中被列为负对照，但它的数字只出现在结论中，没有表。
- 语法："(0.263, 0.198, and 0.255; Table~\ref{tab:alignment_ablation}), Table~\ref{tab:webkb_signed} isolates the signed operator" 是逗号连接句；需要用句号。

#### 6. 对齐律 / 编码器选择：结论强于证据
- **较早的流程。** 它是用 "the earlier aligner" 测量的。附录报告当前流程使仅结构 MRR 最多变化 +0.141。因此，在部署的流程下 Mutual-10NN 是否仍能正确地对编码器排序，是未经检验的。请重新运行，或在引言和摘要层面的论断中说明这一点。
- **"10 of 10 cases" 没有听起来那么有力。** PubMed 有三个候选编码器，BookHis 有两个，因此随机选择分别有 1/3 和 1/2 的概率正确。这些图上的图内相关性是 "absent"（$-0.175$、$0.065$），然而选择仍然 "correct"，这表明 10/10 的区分力多么有限。请报告随机水平的命中率，或遗憾值（所选编码器损失的 MRR）。
- **选择使用了错误的得分。** 它以仅结构 MRR 评估，但该方法部署的是融合得分。Mutual-10NN 最高的编码器是否也给出最佳的*融合* MRR？
- **图与说明相矛盾。** 图 1 印出了 "$p = 3.3\times10^{-26}$"，而说明和正文却说 "the coefficients are descriptive" 以及 "rather than as significance tests"。请从图中删去 p 值。
- **合并的 $r$ 被组间差异主导。** 图间密度（WikiCS 在两个轴上都高）和坏视图聚类驱动了它。图内的数字才是相关的，应放在前面。考虑使用带数据集固定效应的偏相关。

#### 7. 度数分解：任何表中都看不到的论断，以及小的不一致
- "Under matching, fused scoring matches or beats text cosine in every degree bucket except two small WikiCS buckets ($d_u = 1$ and 2 to 3, by at most 0.004)" 以及 "drops below text for $d_u$ from 8 to 15 (0.527 versus 0.569)"。表 9 只显示总体的匹配 MRR，因此这两个论断都无法核对。请把匹配的逐桶行加入表 8，或放入附录。
- "for example, 0.139 to 0.225 MRR for WikiCS edges with $d_u$ from 8 to 15"。表 8 对该桶给出的融合值是 **0.133**。请说明 0.139 来自哪次运行。
- **表 8 的 Overall 与表 1（相同设置：SBERT、SIGReg-JEPA、500 个随机负样本、相同划分）。**
  - PubMed 融合是 0.455 对 0.472，结构是 0.352 对 0.362。
  - Cora、CiteSeer 和 WikiCS 在 0.009 以内吻合。合并无法解释 PubMed 的差距，因为每个种子都有 3,000 条边。
  - 请核查，或在说明中解释。
- **缺失的图与改变的负样本。** 表 8 和表 9 中缺少 BookHis 且没有解释；它是五个主要图之一。表 9 还改用了 100 个负样本（"so values exceed Table~\ref{tab:degree_breakdown}"）。说明里注明了这一点，但因此表 9 中的随机值和匹配值与表 1 不在同一尺度上。
- **回退（fallback）描述具有误导性。** 正文写道 "Isolated nodes fall back to text cosine"。表 8 显示，在 $d_u=0$ 时融合得分仍低于文本（Cora 0.443 对 0.452，WikiCS 0.259 对 0.377），因为负样本部分是由结构打分的。该节对机制解释得很好，但 Method 一节中的那句 "When $d_u = 0$, $w(0) = 0$ falls back to calibrated text similarity" 对每个候选而言是真的，对每次排序而言则有误导性。请加上指引。
- **门控的隐性代价。** WikiCS 上低度数的损失很大：在 $d_u$ 为 8–15 时融合为 0.133 而文本为 0.245，在 4–7 时为 0.145 对 0.242。这些桶合计占边的 14%，而 Cora/CiteSeer 的 d≤1 桶占边的 27–43%。关心新节点到小众节点链接的从业者会损失准确性。局限性确实说了这一点（"this costs MRR on low-degree endpoints of every graph"），这很好。在摘要或引言中加一句逐桶总结，会使这一权衡更明确。

#### 8. 少样本锚点：动机不明确，且图所宣称的比正文更多
- **为什么少量锚点很重要。** 在这一设置中，每个观测节点都有文本，因此锚点是免费的（全部 $V_{obs}$）。该节从未说明何时锚点会稀缺，例如分别采集的模态。没有这一点，审稿人会问为什么要做这个实验。
- **与部署方法的设置不同。** 它使用不同的对齐器，仅结构，没有门控。编码器（SIGReg-JEPA 或 Spectral-PPR）也没有说明。m = All 的端点（LLM2Vec 约 0.48，SBERT 约 0.39）与表 1 的仅结构（0.495/0.505 和 0.432/0.412）不符。
- **面板标题夸大。** 图 3b 的标题是 "16 Anchors Lock In Rotation $Q$"，但正文正确地说 "not that the full $k$-dimensional map is identified"。请改名，例如 "16 anchors break the sign/reflection ambiguity"。
- **标题性的差距很薄。** "256 paired anchors (3.1\% of observed nodes) beat text cosine on both LLM2Vec and SBERT"。256 个锚点时 SBERT 约为 0.242 对文本 0.233，差距很小。它只在 WikiCS 上成立，这是唯一一个在所有锚点下仅结构就已胜过文本的图。引言中的 "3.1% paired anchors suffice to beat text cosine on WikiCS" 应保留 "on WikiCS" 并说明这是仅结构。
- **无法验证的论断。** "unpaired GW achieves up to 4$\times$ higher Hits@10 than random rotation on Cora OpenAI emb-3"：Hits@10 既没有绘图也没有列表。说明中的 "exhibits rotational symmetry ambiguity" 是一种解释，仅凭所绘的 ROC-AUC 无法证明。m = 0 时的 GW 约为 0.53–0.56，略高于随机水平。

#### 9. 次要问题
- *Capacity Versus View Control* 以 "SIGReg-JEPA outperforms anonymous BadView-SSL by 2.9 to 13.1$\times$" 开头。比值重新计算无误（BookHis SBERT 2.9×，Cora OpenAI 13.1×）。但以接近下限的基线（0.024 MRR）作比值会放大效应；绝对差值读起来更诚实。
- *Heterophilic*："where half of the top 32 adjacency eigenvalues are negative"：请说明是哪个图，或给出一个范围。
- 小节标题 "Choosing a Text Encoder without Labels" 承诺了一种选择方法，但正文说 "Encoder selection on held-out graphs remains future work"。"Label-free alignment predicts structure-only accuracy" 会更准确。

### 优点（按重要性排序）

1. **如实地报告了负面和混合的结果。** 跨图一节称自己为 "a negative result"，并加入了 PCA 和随机子空间对照，这削弱了它自己的保留率指标。视图对照说明它没有复现定理 2(b)（"These results do not show the practical bad-view penalty predicted by Theorem~\ref{thm:coldstart}(b)"）。度数一节报告了融合在每个图的低度数桶中都有损失，另外还有两次失败的重新校准。这很少见，并能建立信任。
2. **度数分解是这一部分中对门控机制最有用的证据。** 表 8 显示文本与结构随度数交叉：结构在约 4 / 4 / 8 / 16 条边处超过文本，均已对照表格核实。它把各图的度数构成（Cora / CiteSeer 边的 60% / 70% 在 $d_u\le3$，WikiCS 的 86% 在 16+）与表 1 的各图结果联系起来，解释了为什么门控在稠密图上帮助更大。
3. **流行度对照设计得很好。** 度数匹配负样本把流行度降到 0.043–0.095 MRR，而融合在所有四个图上仍高于文本（表 9）。正文坦率地区分了经匹配后仍保留的内容（WikiCS 结构 0.512 对文本 0.377）与未保留的内容（PubMed 结构从 0.522 降到 0.409）。无法匹配的 Cora/CiteSeer 枢纽桶被标出并且未作解释。
4. **容量 × 视图的析因实验是一个细致的对照。** 六个单元格共用同一个训练器及其设置，而 EmbTable + BadView 单元格被正确地称为无信息。它诚实地把表 1 中的大差距重新归因于匿名输入。
5. **有符号算子消融（表 11）很干净。** 它固定对齐和融合，并交叉模式选择与链接得分。结果符合定理 3 的具体预测，即不带 $P_S$ 的幅值模式最差（"Keeping magnitude modes without $P_S$ is the worst variant on every graph"），并且报告了种子级的胜场数。
6. **说明范围限定在应有之处。** 图 1 指出各点共享数据集和划分。对齐律一节称它 "consistent with" 定理 2(a) "but they do not test it directly"。锚点一节把子空间恢复与完整识别区分开。跨图表对每一列使用相同的中心化、投影和归一化。
7. **大多数引用的数字重新计算无误**，对照表 3、4、8 和 11（比值、占比、差距）。例外情况列在 W3、W4、W5 和 W7 中。


## 第4阶段章节评审：相关工作（`\section{Related Work}`，main.tex 第376–388行）

结合全文（从摘要到 Limitations）进行评审。共四个 `\paragraph{}` 段落："Inductive cold-start link prediction"（不含引用约343词）、"Structural embeddings and text-attributed graphs"（约71词）、"Graph self-supervised learning"（约87词）、"JEPAs and Platonic alignment"（约100词）。放在结论之前，符合 S.8。

### 缺点（按重要性排序）

#### 1. 论文的主要贡献——度数门控（degree gate）——没有专门的相关工作
修订之后，论文把门控作为主要贡献（"The gate is the paper's main contribution"，图1标题；"the mixing rule, our main contribution"，第3节）。但没有任何段落把它与**用依赖于每个条目的支持度或度数的权重来组合两个打分器**的已有工作相比较。仅有的提及是第1段中的一个从句："and weights structure per candidate by the existing node's degree"。审稿人会问 $w = d/(d+\tau_0)$ 是否是新的，并会把它看作一种众所周知的形式：
- **按支持计数的收缩 / 贝叶斯平均加权。** $d/(d+\tau_0)$ 是标准的可信度/收缩权重（以伪计数 $\tau_0$ 向先验做经验贝叶斯收缩）。它在协同过滤中被广泛用于物品和用户基线，以及邻域相似度收缩，例如 Netflix Prize 时期 Koren 的分解/邻域方法工作。
- **特征加权线性堆叠（Feature-weighted linear stacking）**（Sill, Takács, Mackey & Lin, 2009, arXiv:0911.0460）用元特征（如用户的评分数）的线性函数作为权重来混合模型。它是依赖支持度的混合权重最接近的有名先例。
- **混合 / 冷启动推荐器的混合方式**：低交互物品用基于内容的方法，高交互物品用协同方法。论文引用了 DropoutNet 和 PinSage，但只是作为 "content features trained to stand in for missing interactions"。它们并未被呈现为门控所属的切换/加权混合这一系列工作。
- **用于链接预测的门控 / 专家混合（mixture-of-experts）。** Link-MoE（"Mixture of Link Predictors on Graphs"，Ma et al., NeurIPS 2024）根据成对特征，在启发式和 GNN 链接预测器之上学习一个门控。对于"按每个节点对决定对每个打分器信任多少的门控"，它是最直接的现代对比对象。

建议的修改：增加一个简短段落（或替换 SSL 段落；见 #5），标题例如"Score fusion and degree-aware weighting"。该段应引用上述工作，并说明这里的新意。就论文所展示的而言，新意不在函数形式，而在于：(i) 把它应用于冷启动的新节点到已有节点的链接打分，且使用*已有*端点的度数；(ii) 表明它起到跨度数校准作用的对照实验（"Where the gate's gain comes from"）。没有这样的段落，审稿人可能把主要贡献看成一个从未被归功的已知启发式。

#### 2. 缺少度数/流行度偏差和度数感知 GNN，尽管论文的核心分析就是关于度数的
第4.3–4.4节依赖度数（流行度先验 $\beta\log(1+d_u)$、度数匹配负样本、精确度数候选、度数分桶）。相关工作对此只用了一句话："Link-prediction scores also depend on how negatives are drawn, and random negatives can make the task easy \citep{li2023evaluating}"。缺少：
- 链接预测的**流行度 / 优先连接（preferential attachment）基线**。优先连接是经典启发式（Liben-Nowell & Kleinberg, 2007, "The link-prediction problem for social networks"）。论文的"text cosine plus a $\log(1+d_u)$ prior"本质上就是文本 + 优先连接，而且在 arXiv 上它击败了 PGJ。这使得该引用是必要的。
- **推荐评估中的流行度偏差**（如 Abdollahpouri 等关于流行度偏差的工作），与"Part of the gate's advantage is popularity"的讨论直接类似。
- **GNN 中与度数相关的偏差 / 低度（尾部）节点**：例如 Tail-GNN（Liu et al., KDD 2021）、度数专用 GNN 如 DEMO-Net（Wu et al., KDD 2019），以及 Tang et al.（CIKM 2020）"Investigating and mitigating degree-related biases in graph convolutional networks"。这些研究的正是门控所利用的同一事实：结构信号在低度数时不可靠。
- `li2023evaluating`（HeaRT）是困难负样本的正确引用，但该句把度数匹配负样本表述成源自它。HeaRT 的负样本是基于启发式的、针对每个正样本的负样本，而不是度数匹配的。应说明度数匹配是论文自己的变体，或引用其来源。

#### 3. 第1段重复了实验结果且过长（S.9）
"Inductive cold-start link prediction"是一个约343词的单段（超过指南对整节每段6–8行的预算）。其中约三分之一重述了第4节的结果：
- "Trained and tuned on our splits, DEAL beats \method on the two densest graphs, and our degree gate improves DEAL over its best constant weight on every graph with random negatives (Section~\ref{sec:two_tower})."
- "on our five random splits \method beats it on every graph, with or without text fusion, and the degree gate does not improve it over a constant weight."
- "We find a tuned two-tower text model to be a strong baseline: given the same degree-adaptive fusion with text cosine, it comes within 0.014 MRR of our fused structural scores on Cora and CiteSeer and beats them on PubMed, WikiCS and BookHis, so we attribute most of our gain to the fusion rule rather than to the structural encoder"

这些已出现在摘要、引言、第4.3节、结论和 Limitations 中（two-tower 的0.014这一数字在论文中至少出现五次）。相关工作应说明方法之间如何不同，而不是报告 MRR。此外，该段涵盖四个主题：邻域 GNN、特征填补/对齐式冷启动（Cold-Brew、DEAL、LEAP）、推荐器冷启动，以及纯文本/two-tower 和评估。应把它拆成两段（例如"Cold-start and inductive link prediction"和"Score fusion and evaluation"；见 #1/#2），并删去数字。

#### 4. 第1段的选择性结果报告遗漏了按时间顺序的 arXiv 结果
"LEAP ... on our five random splits \method beats it on every graph, with or without text fusion"。该限定语是准确的，但在按时间顺序划分的 ogbn-arxiv 上，与文本融合的 LEAP（0.670/0.661）以及带门控的 DEAL 击败了带门控的 PGJ（第4.3节，Limitations）。同样，"our degree gate improves DEAL ... on every graph with random negatives"没有提 two-tower 模型，而对于它，门控在 arXiv 上"no longer beats a constant weight (0.584 versus 0.586)"。如果结果继续留在相关工作中，就必须包含 arXiv 的逆转，因为只读本节的读者得到的印象比 Limitations 所给出的更有利。删除结果（#3）也能解决这个问题。

#### 5. "backed by spectral error bounds" 夸大了理论所覆盖的范围
第1段："We replace local imputation with a single global orthogonal map $Q$ backed by spectral error bounds and requiring no supervised teacher GNN or negative edge sampling"。Limitations 写道："the theory ... does not cover the rectangular ridge-then-polar estimator we deploy, and does not predict MRR"，第2节说定理2(a) "is not a ranking guarantee"。因此，实际部署的 $Q$ 并不受这些界的支持。可改写为例如"motivated by a population-level spectral bound"。另外，"requiring no ... negative edge sampling"对编码器和映射成立，但 $\tau_0$ 仍在验证链接上调参（引言中已说明）。应使该限定语与引言的括号说明保持一致。

#### 6. 第1段夸大了邻域 GNN 的失败："all collapse on degree-zero queries"
"GCN ..., GraphSAGE ..., SEAL ..., and BUDDY ... generalize to unseen edges when local neighborhoods exist, while heterophilic GNNs such as H2GCN ... separate ego and neighbor embeddings under observed connectivity; all collapse on degree-zero queries."带节点特征的 GCN 和 GraphSAGE 仍会根据孤立节点自身的特征（自环/自身项）产生嵌入。H2GCN 的自身/邻居分离明确保留了自身嵌入。在论文自己的结果中，GraphSAGE-ColdStart 性能下降（WikiCS SBERT 上 MRR 为0.110），但并未降到随机水平。SEAL/BUDDY 的子图启发式确实会退化。建议："lose their neighborhood signal and reduce to feature-only scoring on degree-zero queries"。H2GCN 这一从句放在冷启动段落里也显得别扭，它应归入异配性（heterophily）讨论，而该讨论目前完全没有相关工作（见 #7）。

#### 7. 审稿人会期待的其他缺失工作线
- **异配链接预测 / 带符号谱方法。** 定理3和第4.8节声称"signed spectral recovery"，但仅有的异配引用是 H2GCN（一个节点分类模型）。应有：异配感知的链接预测，以及带符号/负特征值的工作线。我确信存在的例子：GPR-GNN（Chien et al., ICLR 2021），它学习带符号的多项式滤波器；以及 Platonov et al.（在 Setup 中仅作为数据集来源被引用）。此外，Platonov 论文的批评也适用于论文所依赖的 WebKB 结果。
- **通过 Procrustes / Gromov-Wasserstein 的跨空间对齐。** 该映射（Procrustes、GCV-ridge、polar）和无配对的 $m=0$ 实验来自跨语言词嵌入对齐：Mikolov et al. 2013（"Exploiting similarities among languages for machine translation"）、Xing et al. 2015（正交变换）、Conneau et al. 2018（MUSE，"Word translation without parallel data"）、Alvarez-Melis & Jaakkola 2018（"Gromov-Wasserstein alignment of word embedding spaces"）。同样相关的还有模型拼接 / 相对表示（Moschella et al., ICLR 2023）。这些都没有被引用，而且相关工作除了把对齐步骤当作论文自身贡献的主张之外，完全没有讨论它。
- **用于 TAG 链接预测的基于 LLM 和 LM+GNN 的方法。** 第2段引用了 GIANT、GLEM、TAPE、OFA，但没有引用针对 TAG 上*链接预测*或使用冻结 LM 嵌入加简单解码器的工作（例如 SimTeG，Duan et al. 2023，"SimTeG: a frustratingly simple approach improves textual graph learning"；以及作为图推理器的 LLM 工作，如 GraphGPT 或 LLaGA）。由于论文方法保持文本编码器冻结，且其最强基线是文本塔，"We instead keep the text encoder frozen"这一说法需要这样的上下文。
- **知识图谱中基于文本的归纳链接预测**，其中未见实体只带描述：例如 BLP（Daza, Cochez & Groth, WWW 2021，"Inductive entity representations from text via link prediction"）和 KG-BERT。这是同样的"有文本、无边的新实体"设定，且可直接比较。论文自己的"future directions"也提到了多关系 KG。
- **归纳式基于特征的节点嵌入**：例如 Graph2Gauss（Bojchevski & Günnemann, ICLR 2018）仅凭属性嵌入未见节点。可选，但它是早期的冷启动归纳基线。
- 不使用邻域的基于蒸馏的链接预测（例如 LLP，"Linkless link prediction via relational distillation"，Guo et al., ICML 2023）是一种特征上的 MLP 打分器，与 Cold-Brew 类似。可选。

论文现有51条参考文献（C.3 建议60+，主流主题90+），加入上述8–12条也能解决参考文献数量问题。

#### 8. SSL 段落与贡献联系薄弱，且含有一个不清楚的说法
- "Image SSL objectives, contrastive \citep{chen2020simclr} or free of negatives \citep{grill2020byol,zbontar2021barlow,bardes2022vicreg}, and spectral contrastive analysis of augmentation graphs \citep{haochen2021spectral} do not separate cross-modal topology and text."不清楚"separate"是什么意思，也没人期望图像 SSL 做到这点。真正的联系是 HaoChen 等的谱对比损失是最接近的先前 SSL 谱分析，论文的算子视角（$K_S$、特征向量）正是建立在它之上。应明说这一点（"our analysis follows the augmentation-graph spectral view of HaoChen et al., applied to two modalities"）。
- "Graph-JEPA \citep{skenderi2024graphjepa} targets graph-level classification on a 2D hyperbola"：措辞奇怪（它预测双曲线上的子图潜在坐标；任务是图级分类/回归）。建议："predicts subgraph embeddings on a 2D hyperbola for graph-level tasks"。bib 键写的是2024，但条目写的是 TMLR 2025。请核对年份。
- 既然论文现在把门控视为主要贡献，并发现"view design alone has no consistent effect on real graphs"，该段可缩减为两句。这样可以在 S.9 的4段预算内为 #1/#2 腾出空间。

#### 9. "JEPAs and Platonic alignment" 段落：归属与措辞问题
- "\citet{balestriero2026prh} proved this for whitened good-view JEPAs, introduced Epps-Pulley SIGReg"。方法第3.2节把它称为"LeJEPA's Epps-Pulley SIGReg anti-collapse loss"，却引用了 `balestriero2026prh`（题为"Proving and Improving the Platonic Representation Hypothesis with JEPAs"）。SIGReg 由 LeJEPA 提出（Balestriero & LeCun, 2025, "LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics"）。应把 SIGReg 归于 LeJEPA 并添加该 bib 条目，除非 PRH 论文确实提出了它。请对照论文核实（C.2）。
- 两篇 Balestriero 2026 条目的 arXiv 编号为 `2610.39302` 和 `2611.41696`。2026年的 arXiv 编号后缀为五位数是有效的，但第3阶段的参考文献检查应确认这两篇确实以这些标题存在。许多框架依赖于它们。
- "leaving learned non-identity predictors open"是关于先前工作未做什么的说法，没有引文或章节引用。请确保它准确。
- "We extend this theory to attributed graphs, bound cold-start link error, prove signed spectral recovery ..., and automate cross-modal regularization via closed-form GCV-Ridge-Polar alignment."这是贡献列表而不是定位，而且"automate cross-modal regularization"并不是理论所涵盖的内容（见 #5）。最后一句（"Empirically, the aligned structural score is most useful as a degree-weighted complement ..."）又是结果，并且与结论重复。
- "\citet{huh2024platonic} conjectured that representations across modalities converge with scale."没问题，但 Huh 等还用互 k-NN *测量*了跨模态核对齐。这恰恰就是论文的 Mutual-10NN 诊断（第4.5节），应在此处给予归功（C.1）。按现有写法，读者可能以为 Mutual-10NN 是原创的。

#### 10. 顺序和侧重点与修订后的叙事不符
本节按论文旧的顺序展开（结构编码器 → SSL 视图 → Platonic 理论），而摘要/引言现在以门控为先，并把 PGJ 视为若干结构打分之一。建议顺序：(1) 冷启动/归纳链接预测，包括 DEAL/LEAP/Cold-Brew/推荐系统冷启动；(2) 打分融合、门控以及度数/流行度效应（新增，#1–#2）；(3) TAG、冻结编码器和跨空间对齐；(4) JEPA/Platonic 理论与图 SSL 合并。这是四段，符合 S.9。

#### 11. 次要问题
- "Text-only scorers, from raw cosine over frozen embeddings to a two-tower model trained on observed edges \citep{huang2013dssm,yi2019sampling}"。DSSM 和 Yi et al. 是合适的 two-tower 引用，但加一句关于双编码器检索（例如 DPR，Karpukhin et al. 2020）会使 two-tower 基线的渊源更清楚。可选。
- 引用密度不均（C.4）：第1段承载了大部分引用；对齐步骤和门控（两个方法论组成部分）都没有引用。
- "\method instead decouples a label-free structural encoder from a closed-form alignment"，三句之后又是"We replace local imputation with a single global orthogonal map $Q$ ..."。同一段落中有两个对比陈述，部分重复。请合并。

### 优点（按重要性排序）

1. **对最接近的基线定位诚实。** DEAL 被称为"closest to our setting"，并准确地用一句话描述了差异；本节还坦率指出，调优后的 two-tower 和 DEAL 在较大图上是更强的结构输入，并且门控"does not improve" LEAP。这种坦诚与 Limitations 以及用户"准确性优先"的立场一致。只是它应出现在更少的地方（#3）。
2. **引用了正确的冷启动基线，并按机制进行描述**：Cold-Brew（把教师蒸馏进 $k$-NN 填补）、DEAL（结构/属性联合对齐）、LEAP（学习锚点连接），以及推荐器冷启动（DropoutNet、PinSage）。读者可以看出每种方法如何处理零边节点。
3. **存在对评估敏感性的提醒**：引用 HeaRT 说明"random negatives can make the task easy"，并指向度数匹配对照，表明作者意识到常见的审稿人批评。
4. **位置和格式遵循 S.8/S.9**：位于结论之前，四个 `\paragraph{}` 主题，无子节。
5. **每段以对比句结束**（"We instead keep the text encoder frozen and align a separate structural encoder to it"；"test view design under matched encoder capacity, where we find no consistent effect"），这是好的做法，并且对论文自身发现的描述是准确的。
6. **理论渊源归属清晰**：Platonic Representation Hypothesis 与好视图/坏视图的干扰因素框架被归功于其来源，而没有被当作新成果。


## 第4阶段章节评审：结论与讨论（含 Limitations 与未来方向）

范围：`paper/main.tex` 中的 `\section{Conclusion and Discussion}`（第390–401行）：开头的总结段（P1，约253词）、Roman-empire / 无配对段（P2，约97词）、"Two architectural limits"段（P3，约92词）、`\paragraph{Limitations.}`（P4，约303词）和未来方向段（P5，约51词）。我对照 §4.3（门控、DEAL、LEAP、arXiv、成本）、§4.4（度数）、表15（`tab15_chrono_arxiv.tex`）和表2（`tab2_heterophilic.tex`）核查了各项主张。

---

### 缺点（按重要性排序）

#### 1. P1 陈述了门控的两个结果却没有其条件，且 arXiv 表与其中一个的现有写法相矛盾（G.5）

- **"The gate also improves a supervised two-tower model over its best constant weight"**（P1）。该句没有给出条件。在按时间顺序划分的 arXiv 上，论文自己报告 *"for the two-tower model it no longer beats a constant weight (0.584 versus 0.586)"*（§4.3，arXiv 段；表15）。摘要保留了条件（"On random node splits the gate also improves a supervised two-tower model and DEAL"），但结论丢掉了它。结论接着说"the case for label-free structure rests on random node splits"。这修正了关于 PGJ 的说法，但没有修正关于 two-tower 模型的说法。修改：写成"On random node splits the gate also improves …"，或加上"but not on the chronological arXiv split"。
- **"Under chronological arrival on ogbn-arxiv the gate still beats one constant weight"**（P1）。在 arXiv 上，只有当 τ₀ 网格从 [0.1, 20] 放宽到 [0.1, 500] 后，门控才获胜。使用原始网格时，它在度数匹配负样本下失败（−0.003 和 −0.020）。摘要保留了这个条件（"once τ₀ may exceed 20"），结论丢掉了。放宽还是不对称的：表15只给 DEAL 和 two-tower 窄网格，而且 DEAL "chooses 20 on every seed, so its gated score may be understated"。结论应写"once τ₀ may exceed 20"。Limitations 段应说明 arXiv 网格是在窄网格失败后才放宽的，且基线没有得到同样的放宽（见 W3）。
- **"and does the same for DEAL on every graph with random negatives"** 是准确的（8胜2平，两个平局都是匹配负样本）。照现有写法即可。

#### 2. "The structural score matters less than how much it is trusted" 没有得到支持，且下一个从句反驳了它（G.5）

P1：*"The structural score matters less than how much it is trusted: with the same gate, link-supervised structure scores higher than our label-free \method on the larger graphs …"*。冒号后给出的证据表明，在固定门控下，*结构打分的选择*会改变结果。门控固定时，DEAL 在20次比较中有17次胜过 PGJ，tower 以最多0.035 MRR 胜出，而 PGJ 以0.011到0.086胜过每一种 LEAP 融合。门控相对常数权重自身的优势为0.006到0.057。这些范围有重叠，因此论文无法说哪个因素更重要。该句还与门控对 LEAP 完全无益这一事实相冲突。建议改写："Given the gate, which structural score is used still matters: link-supervised structure scores higher than label-free PGJ on the larger graphs, …"。引言中有类似的一句"we find that it, rather than the structural encoder, is what makes structure useful in cold start"，它在本节之外，但应相应弱化。

#### 3. Limitations 段遗漏了实验中报告的若干限制（S.7）

这些在正文中有记录，但在 P4 中缺失：
- **τ₀ 网格边界与事后放宽。** 验证对 LEAP 在每个划分上、对 arXiv 上的 PGJ 以及对 arXiv 上的 DEAL 都选择了网格顶端（τ₀ = 20）。网格只对 PGJ 放宽了（对 LEAP 作为检查也放宽了）。这是协议上的限制，应放在"Third"中 arXiv 一句旁边。
- **度数匹配在每个图上都不完整，而不仅仅是 Cora 和 CiteSeer。**"Finally, on Cora and CiteSeer the highest-degree endpoints cannot be degree-matched"低估了 §4.3 所说的：*"the matched negatives' mean degree stays below that of the positives' existing endpoints on every graph (for example, 69.3 versus 93.3 on WikiCS)"*。P1 中"survives degree-matched negatives"的主张依赖该对照，因此应对所有图陈述此限制。
- **若干支撑结果使用了较旧或不同的对齐器。** Mutual-10NN 对齐律和20对扫描使用"the earlier aligner"，锚点规模实验使用"a simpler low-anchor aligner"。"Fourth"限制（样本内编码器选择）也应说明证据来自较早的对齐器。
- **SIGReg-JEPA 超参数是"tuned earlier in development"**（Training cost 段），而基线是在验证集上按种子调参的。读者会问该调参是在哪些图或划分上进行的。如果是在评估图上，则给了 PGJ 一个未经度量的调参优势，论文应当说明。
- 主要图上**三个种子**，若干关键差距"within one to two seed standard deviations"（Cora 和 CiteSeer 对 tower）。自助法（bootstrap）区间覆盖的是测试边，而不是种子或划分。
- **跨图迁移是一个负面结果**（原始目标文本余弦在全部六对上胜过 Q_src），但引言仍在宣传"up to 98.7% retention"。结论和 Limitations 段都没有提到。加一个从句即可解决。没有它，只读引言和结论的读者会得到错误印象。
- **缺失的基线家族。** 没有微调或 LM-图的 TAG 方法（GIANT、GLEM、TAPE、OFA 在相关工作中被引用但未运行）。文本编码器全程冻结。这是合理的范围选择，但应当声明。

#### 4. Limitations 分散在三段中，其中两段标注有误

P2（"Two empirical negative controls delineate the theoretical boundary of Theorem~\ref{thm:align}"）、P3（"Two architectural limits define practical scope"）和 P4（"Our evidence has six limits"）都是限制，因此本节在三处共有约十条限制。具体问题：
- 在 P2 中，只有 Roman-empire 是负对照。无配对的 m = 0 结果是对齐过程的限制，而不是定理1的限制。"delineate the theoretical boundary"夸大了单个处于随机水平的数据集。
- P3 的"First"项（是匿名特征而非视图解释了坏视图差距，因此"the empirical case for good views over bad views on real graphs remains open"）不是*架构*限制。它说的是定理2(b)在真实图上没有支持，应与 P4 中的"Fifth"（理论范围）放在一起。
- **新结果首次出现在结论中。** Roman-empire 的数字（0.527 ROC-AUC；0.057 对 0.054 MRR）在其他任何地方都没有出现。表2没有 Roman-empire 行，setup 段只是把它称为"as a negative control"。要么把它加入表2和 §4.9，要么在这里删去这些数字。
- **未经检验的主张。** P3："on warm-start node pairs where pairwise encoders such as BUDDY remain stronger"。没有运行热启动实验，因此需要加限定（"likely remain stronger"）。
- 建议结构：保留 P4 作为唯一列表，把 P2 和 P3 折叠进去作为单行条目。这使本节缩短约100词，并去掉已经不对的"six limits"计数。

#### 5. P4 很长，各项不均衡，且计数与内容不符

"Our evidence has six limits."其中"First"包含两个独立的限制（无标签结构落后于有监督结构，以及门控对 LEAP 失效）。"Third"包含四个（领域与语言、小规模 WebKB、按时间顺序划分、基线没有在所有候选上排序）。以约303词计，每项限制应有一个简短的引导从句，便于读者浏览列表。要么去掉计数，要么让每个编号项只对应一个限制。粗体或斜体的引导语会有帮助（"*Structural input.* …"、"*Generality of the gate.* …"、"*Splits.* …"）。

#### 6. P1 大多是摘要的转述，几乎没有增加解读（S.10）

P1 中几乎每一句都与摘要或引言的某句对应：门控击败最佳常数权重、在匹配负样本和全排序下仍成立、跨度数排序、帮助 two-tower 和 DEAL 但不帮助 LEAP、arXiv、有链接监督的结构得分更高、Spectral-PPR 便宜、Mutual-10NN。新内容只有框架句（"does not have to choose between text and structure"）、"the case for label-free structure rests on random node splits"，以及"cross-degree calibration rather than a measure of each node's reliability"的解读，而后者已在引言和 §4.3 中出现。缺少：
- **实践指导。** 从业者何时应使用门控、与什么搭配？例如：在宽网格上调 τ₀；在时序图上加入流行度先验，因为表15中最佳的 PGJ 得分是门控 + 先验；有标签时，有链接监督的结构打分是更好的输入。
- **对 LEAP 失败的解释。** §4.3 说"we have not established what separates them"。结论正是提出假设的地方。例如，LEAP 对高 PageRank 节点的锚定可能已经编码了度数，所以基于度数的门控没有增加任何东西。这将直接联系到一项未来工作。
- **arXiv 结果的含义。** 在时序到达下流行度占主导，这表明随机划分的冷启动基准低估了流行度基线。这是对社区更广泛的一点，而论文有数据可以说明。

#### 7. 未来方向并不是从刚列出的限制中得出的

P5 以"These boundaries point to three open directions"开头，然后列出增量谱更新、热启动初始化和多关系 P_r。三者都没有解决论文自己指出的主要未决问题：为什么门控对 LEAP 失效、无标签结构能否在按时间顺序到达下竞争、在留出图上验证 Mutual-10NN（P1 提到了这点，但 P5 没有），以及消除跨度数混合成本（Limitations "Second"）。要么改写开头（"Beyond these limits, …"），要么用针对所列限制的方向替换其中一两项。

#### 8. 较小的问题

- "training-free Spectral-PPR offers **most of the benefit** at a fraction of the training cost"（P1）。"Most of the benefit"没有定义：什么的、与什么相比？在 arXiv 上，带门控的 Spectral-PPR（0.603）落后于带门控的 SIGReg-JEPA（0.658），差距超过门控自身的增益。请给出条件（"on the five random-split graphs"）或一个数字。
- "weighting a structural score by that node's observed degree improves on text alone across five text-attributed graphs"（P1）。常数权重同样优于单独文本，所以这句话并没有把功劳特别归于*门控*。下一句修正了这点，但开头的主张可以为与 W1 一致而写成"on random node splits"。
- "trails it by 1.2×"（P3）。这个比值的说法是反的；§4.6 说"our EmbTable + GoodView encoder leads EmbGCN + BadView by 1.2×"。"is 1.2× lower on Cora"读起来更清楚。
- "Stage 1 is transductive over G_obs"（P3）。应说明这在实践中的代价：新边需要重新拟合编码器和 Q。P5 的第一个方向假定读者已经知道这一点。
- "with almost no shared latent states between K_S and K_T"（P2）是把解释当作事实陈述。"plausibly sharing few latent states"会更准确。

---

### 优点（按重要性排序）

1. **负面结果被如实报告。** 结论直接说门控"does not improve LEAP, so it is not a fusion rule for every structural score"，在 arXiv 上"popularity and link-trained baselines fused with text score higher than \method"，以及"the case for label-free structure rests on random node splits"。Limitations "First"说"we make no claim that self-supervised structure beats supervised link learning"。很少有论文承认这么多，这能建立信任。
2. **它解释了主要机制，而不只是数字。**"a cross-degree calibration of structure against text rather than a measure of each node's reliability"是真正的解读，由精确度数和全排序对照（表13）以及分桶判别分析支撑。它告诉读者门控做什么、不做什么。
3. **限制具体且有量化。** 它们给出了0.014 MRR 的差距，对 LEAP 引用"our own port of the released code"，承认基线没有在所有候选上排序，并指出理论"does not derive the degree gate, does not cover the rectangular ridge-then-polar estimator we deploy, and does not predict MRR"。最后一句诚实地陈述了理论与方法之间的差距。
4. **大多数主张都带有条件。**"with random negatives"（DEAL）、"in sample"（Mutual-10NN）、"on the larger graphs"（有链接监督的结构）和"needs validation on held-out graphs"。例外情况列在 W1 中。
5. **确实包含负对照。** Roman-empire 作为接近随机的对照，以及无配对对齐的失败模式，表明作者寻找过方法应当失败的情形。W4 指出它们应放在结果和 Limitations 段中，但内容是有用的。
6. **未来方向具体且可检验**（增量谱更新、用 ŝ_v 初始化有一到三条边的节点的热启动预测器、关系专用 P_r），即使它们不是最紧迫的（W7）。


## 第4阶段章节评审：附录（A 证明、B 实现细节、C 对齐消融）

评审范围：`paper/main.tex` 中 `\appendix` 之后的全部内容（第412-513行），结合全文和表格阅读。以指南 AP.1-AP.8 作为最低标准。只读评审；未改动任何源文件。

---

### 跨节总结（按重要性排序）

1. **正文中的若干实验没有附录条目，因此无法仅凭论文复现。** 按时间顺序划分的 ogbn-arxiv、调优的 two-tower 模型、DEAL、门控消融机制（固定 w 网格、β 先验网格、度数匹配与精确度数负采样、bootstrap、六个度数桶）、合成理论验证世界（图2）、跨图迁移、少样本配对对齐器的锚点采样、Sup-MLP / GraphSAGE-ColdStart / Text-kNN-Struct 基线，以及计时设置，全部缺失。two-tower 模型和 DEAL 承载着论文的核心主张"the gate carries over to another scorer"。LEAP 是唯一得到移植描述的基线。
2. **附录 B 在若干地方与正文矛盾（AP.4）。**"All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits across 3 random seeds"对按时间顺序划分的 arXiv 不成立。给出的唯一 τ0 网格"$\tau_0 \in \{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}$"漏掉了用于 LEAP（gate$_{\text{wide}}$）以及每一个 PGJ arXiv 结果的放宽到"to 500"的网格。"LEAP is z-scored on random validation pairs before fusion, like \method's scores"与正文冲突，正文中 PGJ 的矩是"estimated strictly on random non-isolated pairs inside $V_{\mathrm{obs}}$"。
3. **证明大体正确，但依赖一个未陈述的假设，并含有几处具体的疏漏。** 未陈述的假设是 $\Pi_S$ 和 $\Pi_T$ 的两个边缘分布都等于 $p$。疏漏包括：$Q^\star$ 的公式有误、定理2(a)中把 $F$ 与 $V$ 等同、Eckart–Young 一步的归因有误，以及未推导的 $K_{\mathrm{bad}} = K_S \otimes K_\nu$。详见下文。

---

### 附录 A：定理1、2、3的完整证明

#### A.1 定理1的证明（Graph Platonic Alignment）

**缺点（按排序）**

1. **未陈述 $\Pi_m$ 的两个边缘分布都等于 $p$（以及 $\Pi_m$ 对称）的假设。** 第一个展开式"$= 2\,\mathrm{tr}(H_m^\top D H_m) - 2\,\mathrm{tr}(H_m^\top \Pi_m H_m)$"仅当 $z$ 和 $z'$ 各自都服从 $p$ 时才成立。同一假设也是以下主张的基础：$v_0 = D^{1/2}\mathbf{1}$ 是 $K_S$ 和 $K_T$ 的特征值为1的特征向量，以及谱位于 $[-1,1]$ 内。第2节本身说真实图上随机游走的边缘分布不同于 $D$（"this gap between idealized $D$ and walk marginals"）。因此该假设应写进定理，而不是隐含。定理3的证明也需要它（"equivalently $\mathbb{E}_u[f_S(u)f_S(u)^\top] = \mathbb{E}_v[f_S(v)f_S(v)^\top] = I_k$"）。
2. **$Q^\star$ 的公式中转置位置有误。** 证明写道"$F_S^\star = F_T^\star Q^{\star \top}$ with $Q^\star = R_S R_T^\top$"。由 $F_S^\star = V R_S$ 和 $F_T^\star = V R_T$，求解 $V R_T Q^\top = V R_S$ 得 $Q^\star = R_S^\top R_T$。证明也从未展示唯一性，而定理声称了唯一性。只需一行：因为 $F_T^\top F_T = I_k$，所以 $Q^{\star\top} = F_T^{\star\top} F_S^\star$。
3. **在一般情形下特征向量可能没有良好定义。** 定理说 $f_S^\star, f_T^\star$ "span the top-$k$ ... eigenvectors $V_S, V_T$"，但当 $\Pi_S \ne \Pi_T$ 时只假设了混合间隙 $\delta_k$。如果没有 $\lambda_k^{(S)} > \lambda_{k+1}^{(S)}$ 和 $\lambda_k^{(T)} > \lambda_{k+1}^{(T)}$，则"the"前 $k$ 子空间并不唯一。界对任何有效选择仍然成立，证明应当这样说明。Ky Fan 的"当且仅当"也需要该间隙。
4. **"lie in $[\lambda_k^{(S)}, 1)$"使用了半开区间。** 不连通的潜在图的特征值1重数大于1，正文本身也提到这点（"trivial eigenvalue-1 modes"）。区间应为 $[\lambda_k^{(S)}, 1]$，或证明应假设连通。
5. **证明没有说明使用了哪个 Davis–Kahan 变体。** 它是对 $v_0^\perp$ 内残差 $K_T V_S - V_S\Lambda_S$ 应用的单侧（混合间隙）sinΘ 定理。从 $\|\sin\Theta\|_F$ 到 Procrustes 距离的 $\sqrt{2}$ 一步是标准的，但没有引用（例如 Yu, Wang & Samworth 2015 或 Cai & Zhang 2018）。
6. 次要：定理陈述混用了"$Q^\star f_T^\star(x) = f_S^\star(u)$"（文本 $x$、节点 $u$）和潜在状态的表述，而证明的结论是"$h_S^\star(z) = Q^\star h_T^\star(z)$"。统一使用一种记号会有帮助。节标题把"Theorems 1, 2, and 3"写死了，而不是使用 `\ref`。

**优点**
- 简短且自成一体，到 Ky Fan 的变分归约易于理解。
- 结尾的说明"we do not prove a bound connecting the two"（核差异与 Mutual-10NN 之间）是诚实的，避免了实验部分夸大。

#### A.2 定理2的证明（Cold-Start Link Error and Nuisance Leakage）

**缺点（按排序）**

1. **(b)部分是断言了坏视图算子而不是推导它。** 文本说"A bad-view SSL objective pairing two corruptions of the same node ... induces the product operator $K_{\mathrm{bad}} = K_S \otimes K_\nu$"，证明把它当作给定。如果两个视图来自*同一*节点，则配对核的世界因子应是恒等（同一个 $z$），而不是 $K_S$。$K_S$ 因子需要额外的建模，例如编码器中边上的消息传递。正文确实称其为"constructed product model"，但附录应把该模型作为定义或假设陈述，并解释为什么世界因子是 $K_S$。按现有写法，细心的读者会把它视为一个漏洞。
2. **(a)部分没有声明就把 $F_m$ 与 $V_m$ 等同。** 证明写道"$\Delta_{\mathrm{mat}} = D^{1/2}(H_T Q^\top - H_S) = V_T Q^\top - V_S$"。由 A.1，$F_m^\star = V_m R_m$，所以右边是 $V_T R_T Q^\top - V_S R_S$。该等式只有在固定基 $R_S = R_T = I$ 之后，或把 $R_m$ 吸收进 $Q$ 之后才成立。一句话即可修正。
3. **$k_{\mathrm{nuis}}$ 的含义不清，且 $|\mathcal{N}| \ge 2$ 是隐含的。**"at least one pure nuisance mode enters the top-$k$ eigenspace"需要至少两个干扰状态。$k_{\mathrm{nuis}}$ 从未被定义为一个计数；它应为 $\min(|\mathcal{N}|-1, \#\{i \le k : \lambda_i^{(S)} < \beta_\nu\})$ 加上任何高于 $\lambda_k$ 的混合模式 $\lambda_i\beta_\nu$。证明也没有提到这些混合模式，尽管当 $\lambda_1^{(S)}\beta_\nu > \lambda_k^{(S)}$ 时它们同样会进入前 $k$。
4. **下限论证是逐列进行的，但界是针对整个 $Q$ 的。**"each displaced unit-norm eigenvector contributes $\sqrt{2}$"是逐列论证。更清晰的陈述是 $\|V_S - V_T Q^\top\|_F^2 = 2k - 2\,\mathrm{tr}(V_S^\top V_T Q^\top) \ge 2k - 2(k - k_{\mathrm{nuis}})$，因为 $V_S^\top V_T$ 的秩至多为 $k - k_{\mathrm{nuis}}$。这涵盖了每个 $Q$ 和 $V_S$ 的每个基。证明还需要说明 $V_T$ 是作为仅关于 $z$ 的函数被提升到乘积空间的。
5. **下限适用于对齐，而不是打分误差。** (b)部分界定的是对齐误差，而(a)部分的 RMSE 被 $\|P_S\|_{\mathrm{op}}\cdot$ 对齐误差从*上方*界定。因此，若没有 $P_S$ 奇异值的下界，对齐的下限并不能给出冷启动 RMSE 的下限。定理标题"Cold-Start Link Error and ... Nuisance"会引导这种读法。加一句话可避免读者过度解读。

**优点**
- (a)部分的恒等式精确且正确，其对白化的使用（$\mathbb{E}_u[s_u s_u^\top] = I_k$）很清楚。
- 好视图的特征分析（$K_S \otimes \sqrt{\pi_\nu}\sqrt{\pi_\nu}^\top$，干扰特征值为零）是正确的，且边界情形处理得诚实："If $\lambda_k^{(S)} \le 0$ ... the conclusion does not follow."
- 检验 $\mathbb{E}_\nu[f_{\mathrm{nuis}}(z,\nu)\mid z] = 0$ 是正确的。

#### A.3 定理3的证明（Learned Linear Predictor）

**缺点（按排序）**

1. **PSD 下限被归因到了错误的结果。** 证明说"By the Eckart-Young theorem, any rank-$k$ positive-semidefinite approximation of $K_S$ incurs Frobenius error at least $(\sum_{\lambda_i < 0} \lambda_i^2)^{1/2}$."Eckart–Young 涉及的是秩约束。该界实际来自对称矩阵到 PSD 锥的距离 $\|K - \Pi_{\succeq 0}(K)\|_F = \|K_-\|_F$（Higham 1988），并且对任何秩都成立。定理陈述还使用了"link-kernel error"，却没有定义是哪个矩阵（例如 $F P F^\top$）在逼近 $K_S$。
2. **陈述与证明不一致。** 定理说"retains only positive homophilic modes whenever at least $k$ positive modes exist"，但证明说"whenever at least $k$ non-negative modes exist"。零模式在两处应以同一方式处理。
3. **证明从未去除平凡模式。** 第2部分从"general symmetric graphon kernel"中选取 $k$ 个最大的 $|\lambda_i|$。对于归一化核，最大的是 $D^{1/2}\mathbf{1}$ 上的平凡 $\lambda_0 = 1$，A.1 通过中心化把它去掉。证明应说明中心化在此同样适用，或 $K_S$ 取在 $v_0^\perp$ 上。
4. 第1部分的保留说明"it does not constrain every decoder built on identity-trained embeddings"很好。但它也意味着"collapse"的主张比正文标题"Identity-predictor collapse"所暗示的要弱，正文中加一个交叉引用会有帮助。
5. 次要：梯度步"$2P - 2(F^\top K_S F)^\top$"是正确的，但"(for symmetric $K_S$)"出现在结论之后。证明应像定理一样在开头就假设对称。

**优点**
- 第2和第3部分正确而整洁。内部二次型、值 $k - \|F^\top K_S F\|_F^2$、带等号条件的两步不等式（$K_S$ 不变性加 $K_S^2$ 的前 $k$）以及等变性检验 $P^\star(V Q^\top) = Q P^\star(V) Q^\top$ 全都成立。
- 证明诚实地处理了并列（"When $|\lambda_k| = |\lambda_{k+1}|$, several such subspaces exist"）以及符号相反而大小相等的情形。

#### 附录 A 的组织
- 没有开头一句说明各证明共同假设了什么（有限世界、共享边缘 $p$、对称 $\Pi$、中心化）。一个假设段落就能同时消除 A.1 的第1项和 A.3 的第3项。
- 证明没有提到所部署估计器的差距：矩形的 ridge-then-polar $Q$、$s_u$ 的行归一化（它破坏了(a)部分所用的白化），以及对称化的批量岭回归 $P^\star(Z)$。Limitations 段已涵盖这些（"does not cover the rectangular ridge-then-polar estimator"）；在 A.2 和 A.3 末尾加一个指引会有帮助。
- 正文中需要推导的方法主张在附录里都没有推导：PPR 特征值映射"$\tilde{\lambda}_i = (1-\alpha)\lambda_i / (1 - \alpha \lambda_i)$"、"Scaling the integral by batch size $B$ maintains full effective rank"，以及半域求积的"exact numerical equivalence"。最后一个很容易：因为 $\hat\phi(-t) = \overline{\hat\phi(t)}$ 且 $\phi$ 为实函数，被积函数是偶函数。这些都很短，可以作为备注放入。

---

### 附录 B：实现细节与超参数

#### 缺点（按排序）

1. **缺少头条主张所依赖的实验的条目。**
   - **Two-tower**：没有给出任何"8 settings"（损失、宽度、学习率、轮数、InfoNCE 温度、批大小、塔深度、优化器），也没有说明"stopping epoch"如何选取。表7给出525K参数，但没有描述架构。
   - **DEAL**：没有移植描述。缺少学习率和轮数网格（表12只说"100 to 800 epochs"）、嵌入维度、负采样、是否使用了发布的代码，以及确切的"cross score"。表12说在大多数划分上选择了最长训练时长，所以网格很重要。
   - **按时间顺序的 ogbn-arxiv**：没有条目。缺少 SBERT 模型以及标题和摘要如何截断、有向引用的处理、2018年或2019年之后论文之间的边以及指向2018年验证集的边如何处理、验证边的数量、划分固定时"3 seeds"之间有什么变化，以及放宽后的 τ0 网格取值。
   - **门控消融**（表10、13）：缺少固定 w 网格、"+ prior"的 β 网格、度数匹配负样本如何抽取（"closest degree"，如何打破并列）、精确度数候选如何构造、bootstrap 重采样次数、"per-degree logistic"的六个度数桶边界，以及第4.3节中的线性判别。
   - **合成验证**（图2、"285 worlds"、"800-node 4-block cyclic SBM"）：没有生成细节。缺少世界如何采样、"half clustered"是什么意思、文本模态和 $\Pi_T$ 如何构造，以及神经双层优化设置。
   - **其他基线**：Sup-MLP-Link（宽度、轮数、lr）、GraphSAGE-ColdStart（零边节点如何嵌入）和 Text-kNN-Struct（$k$、教师）。
   - **跨图迁移**（$k=64$、$Q_{\mathrm{src}}$ 如何拟合和应用、新到新边采样）和**少样本锚点**（$m$ 的取值、锚点如何采样、种子）。
   - **计时**：只有表7的标题给出"one NVIDIA L4 GPU after warm-up"。缺少 CPU、软件版本、Spectral-PPR 特征分解在 GPU 还是 CPU 上运行，以及"warm-up"是什么意思。
2. **与正文矛盾的陈述（AP.4）。**
   - "All experiments use strict zero-leakage 70\% / 15\% / 15\% node splits across 3 random seeds (5 seeds on WebKB)"。这对按时间顺序的 arXiv 划分是错误的。Amazon-ratings 和 Roman-empire 的种子数未说明（表5说 Amazon 为3）。
   - "$\tau_0 \in \{0.1, 0.5, 1.5, 3.0, 8.0, 20.0\}$"是唯一的网格。正文以及表14–15使用放宽"to 500"的网格（"$\tau_0 \in [0.1, 500]$"、"selected: 50"），其取值从未列出。由于验证在 LEAP 和 arXiv 上每次都落在窄网格的顶端，宽网格的确切点位很重要。
   - "LEAP is z-scored on random validation pairs before fusion, like \method's scores"与第3.1节和算法1冲突，其中 PGJ 的矩是"on random non-isolated pairs inside $V_{\mathrm{obs}}$"估计的。要么 LEAP 那句话错了，要么"like"错了。如果 LEAP 确实在验证节点对上校准，则比较是不匹配的。
   - "All 16 public TAG encoder pairs come from the HuggingFace `Graph-COM/Text-Attributed-Graphs` release"与前一句冲突，前一句说 Platonic-Wiki-BERT 嵌入是作者自己提取的，而表1的16行包含两个 Platonic-Wiki-BERT 行。该句应说明哪些对来自该发布。附录也从未说明这些行使用了"the earlier, unregularized aligner"（表1的匕首符号†）。
3. **核心方法设置缺失或含糊。**
   - **附录中从未陈述 $k$。** 表1中为128，表2的 Amazon-ratings 上为256，WebKB 上显然为32（"top 32 adjacency eigenvalues"），跨图迁移为64。
   - **"one regularized degree-smoothed propagation step"从未被定义**，无论在附录还是正文中：既无公式也无正则化常数。这很重要，因为匹配对照把 EmbTable + BadView 的整个得分都归因于这一步。
   - **PPR 游走训练的"epochs"没有定义。** BookHis 的轮数（100）比 Cora（120）少，而"SIGReg-JEPA trains longer on PubMed and BookHis"。匹配对照使用"120 epochs of 4 steps"，暗示每轮有固定步数，但主训练器每轮的步数以及成本段中提到的"capped number of PPR-walk steps"都没有给出。
   - **SIGReg 权重的缩放含糊。** 正文损失已经乘以 $B$（"$\frac{B}{M}\sum$"），双层目标又除以 $B$（"$\lambda\,\mathcal{L}_{\mathrm{SIGReg}}(Z_{\mathrm{unif}})/B$"）。附录接着说"set the SIGReg weight to $2.0 / B$"。不清楚是 $\lambda = 2.0$ 还是 $\lambda = 2.0/B$ 随后再被除以 $B$。对于主训练器，不清楚"0.05"是否乘以 $B$ 缩放后的损失。
   - 主 SIGReg-JEPA 训练器的嵌入初始化尺度没有给出，尽管匹配对照表明结果依赖于它（"with std 0.5, EmbGCN + BadView led"）。
   - **Spectral-PPR** 缺少特征求解器和容差。对于异配的"symmetric ridge structural link operator $P_S$ fit strictly on $E_{\mathrm{obs}}$"，没有给出岭惩罚和回归目标。
   - 双层编码器的学习率、轮数和批大小没有给出。
   - "SIGReg-JEPA's settings were tuned earlier in development"（正文，成本段）在这里没有解释：在哪些划分上、用什么指标、测试边是否被使用过。审稿人会问这点。
4. **LEAP 移植有一句无法解析，且若干规模未陈述。**"0.0005 times the cross-entropy between the anchor-edge logits and $1/\sigma(\text{shortest-path length})$"：如果 $\sigma$ 是 sigmoid，则 $1/\sigma(\cdot) \in (1, 2)$，这不是有效的交叉熵目标。$\sigma$ 符号还与 $\sigma_S, \sigma_T$ 以及奇异值冲突。编码器的隐藏维度和潜在维度以及优化器没有给出。第三项改动（"chosen on validation"）把评估配置翻倍为 12 × 2，而表7说搜索"covers 12"。说成"12 trained settings, each evaluated with two message graphs"会更清楚。附录还应说明，使用*接下来* $K$ 个最高 PageRank 的节点作为伪新节点是否为发布版本的行为。这些是枢纽节点，不同于真实的冷启动节点，读者会想知道这是否是作者的选择。
5. **记号冲突。**"$M = 128$ slices"重用了 $M$，而第2节把 $M$ 定义为潜在状态的数量。"$(M = 128$ slices)"还在一句话里出现三次，每个数据集组一次。统一写成"$M = 128$ slices throughout"即可。
6. **组织与段落长度（AP.1、AP.6）。**
   - 本节是四个密集的长段，没有超参数表。按数据集的表格（k、轮数、步数、lr、SIGReg 权重、所选 τ0、测试与验证边上限、种子）加上按基线的网格表，会更易于核对和复现。
   - "View controls and unpaired alignment"把两个不相关的实验（因子对照和 GW）合并了。它们应分成独立的段落。
   - LEAP 移植是带有 `\label{app:leap}` 的 `\paragraph`，所以正文的"Appendix~\ref{app:leap}"解析到整个附录 B。把它改成 `\subsection{LEAP port}`，并为 DEAL、two-tower 和 arXiv 增加子节，可以修复该引用并填补第1项中的空缺。
   - 按 AP.8，没有"Appendix"标题。按 AP.7，附录约2–3页，所以不要求目录。

#### 优点（按排序）
1. **LEAP 移植是基线报告的典范。** 它恰好列出相对发布代码的三处偏差并逐一说明理由，包括发现"the released script leaves [the connector] out of the optimizer"。它给出了完整的验证网格（$2\times2\times3 = 12$，与表7一致）、早停规则（40个检查点 × 25轮 = 1,000轮，与表7标题一致）以及融合校准。
2. **GCV-Ridge-Polar 的设置被完整说明**（49个对数间隔的惩罚，其尺度与 $\bar\sigma^2$ 相关，原始/对偶 Gram 选择，polar 因子），校准样本量（5,000对）也是如此。
3. **匹配的因子对照说明得足以重跑**（480步 = 120 × 4、初始化标准差、均匀 SIGReg 批、传播步），并说明了 EmbTable 坏视图的注意事项。
4. Platonic-Wiki-BERT 的提取很具体（检查点名称、`[CLS]`、64个 token、无 pooler），无配对 GW 的设置也完整（ε、迭代、重启、样本量）。

---

### 附录 C：对齐正则化器消融

#### 缺点（按排序）
1. **表和文字都没有说明使用的是哪个结构编码器。** 文字说"identical structural embeddings"。这些值与表1中的 Spectral-PPR 仅结构得分（Cora SBERT 0.255、WikiCS SBERT 0.412）以及表2中 Amazon-ratings 的"PPR (structure)"（0.241）吻合。而论文别处的默认是 SIGReg-JEPA，因子对照报告了"full SIGReg-JEPA ... 0.255 ... on Cora"。读者很容易把 Cora 的 0.255 归到错误的编码器上。文字应说明编码器和 $k$，并说明融合是否关闭（只有表头写了"structure only"）。
2. **"compares five alignment regularizers"与表5不符，表5只有四行**（Unwhitened Stiefel、AutoShrink、GCV-Ridge、GCV-Ridge-Polar）。
3. **头条的与早期流程的比较没有表。**"Across all 16 public configurations, it raises both structure-only and fused MRR ... (64 of 64 comparisons)"给出了具体数字（"0.261 to 0.402"、"0.542 to 0.564"、"0.645 to 0.783"），但论文任何地方都没有早期流程的表。正文反复依赖这一比较（"an earlier, unregularized version of the pipeline"）。附录应包含那张16行的前后对比表，并且对早期流程的描述应超过"used degree-weighted SIGReg and unregularized alignment"。例如：它是带有手动白化开关的 Procrustes 吗？用的是什么 $k$？
4. **Amazon-ratings 的数字在全文中不一致。** 正文说"raises structure-only MRR by 44.3\% over unwhitened Procrustes (0.167 to 0.241)"，但表5中 Amazon 上"Unwhitened Stiefel"为 **0.169**，对应42.6\%。要么两个基线不同（那么请命名0.167的那个），要么其中一个数字已过时。
5. **因果解释被当作事实陈述而没有检验。** 两个例子："degrades WebKB MRR below unwhitened Stiefel because low-variance vocabulary dimensions carry role signal"，以及"unprojected GCV-Ridge drops on Amazon-ratings ... because it breaks exact orthogonality"。两者都没有实验检验，比如按方差分箱的特征消融，或度量 $W$ 离正交有多远。"We attribute ... to"或"consistent with"会更稳妥。把 Cora/WikiCS SBERT 嵌入称为"isotropic transformer embeddings"也值得商榷，因为 sentence-transformer 嵌入通常是各向异性的。更好的描述是"dense"。
6. **表中没有不确定性。** WebKB 的种子方差很大（表2标准差最高达 ±0.11），但文字却根据0.001–0.011的差异给方法排序（"within 0.011 of the best"）。报告标准差，或说明 WebKB 上的差异在种子噪声之内，才是准确的。GCV-Ridge-Polar 只在6列中的3列最佳，未投影变体在3个 WebKB 图中的2个领先。这削弱了"avoids both failure modes"，因为 GCV-Ridge-Polar 在 Wisconsin 和 Cornell 上低于未投影的 GCV-Ridge。
7. 命名：表5的"AutoShrink (hard PCA cap)"与文字的"Hard PCA subspace truncation ($r = \lfloor m/2\rfloor$)"，以及"Unwhitened Stiefel"与正文的"unwhitened Procrustes"。每种方法用一个名字会有帮助。

#### 优点（按排序）
1. 它对自己的方法也如实报告结果：明确说出 GCV-Ridge-Polar *不是*最佳的地方（"unprojected GCV-Ridge leads on Wisconsin and Cornell, and hard PCA leads on Amazon-ratings"）。"within 0.011"的说法对照表格（0.001、0.011、0.004）是成立的。
2. 基准选择动机充分：它涵盖稀疏的词袋、各向异性的 FastText 和 transformer 嵌入，即方法一节声称正则化器所处理的情形。
3. 本节有描述性文字和一张表，符合 AP.5 的要求。正文对它的引用（第3.3节、第4.9节）解析正确，WebKB 的19–34\%增益对照表2的早期流程值（0.217/0.167/0.191）和表5（0.263/0.198/0.255）核实无误。

---

### 通过的检查
- 所有指向附录的 `\ref`（`app:proofs`、`app:details`、`app:leap`、`app:ablation`、`tab:alignment_ablation`）都指向存在的标签。
- LEAP 网格大小（12）、早停窗口（1,000轮）和轮数上限（10,000）在附录 B、表7和表14之间一致。
- 求积节点（"9 knots on $[0,5]$ ... 17 knots on $[-5,5]$"）与第3.2节的偶被积函数主张一致。
- 校准样本量和 τ0 窄网格与正文一致（LEAP 的"selected τ0 is 20, the top of our grid"）。
- 表7中 SIGReg-JEPA 的参数量等于 128 × |V_obs|（例如 Cora 243K ≈ 0.7 × 2,708 × 128；arXiv 11.64M = 90,941 × 128），与 $k = 128$ 一致，附录仍应陈述这一点。


# 第 5 阶段：参考文献核验

## 第5阶段参考文献检查:R1

计数:🟢 3 · 🟡 3 · 🔴 1

---

### balestriero2026prh: 🔴 不通过(bib 条目正确,但该论文被引用的内容并不在其中)

- **已检查:** arXiv 摘要页和 HTML 页面。标题 "Proving and Improving the Platonic Representation Hypothesis with JEPAs" 匹配。作者依次为 Randall Balestriero 和 Yann LeCun。v1 于 2026 年 10 月 29 日发布。未列出期刊或会议,因此 arXiv 条目是当前版本。
- **引用内容(main.tex):**
  - 第 388 行称该论文 "proved this for whitened good-view JEPAs"。此说法有依据:定理 1 假设良好视图且极小化子在旋转意义下唯一,命题 1 在白化条件下推导出该唯一性。
  - 第 388 行称该论文将 "learned non-identity predictors open"。此说法有依据:该论文称学习得到的预测器是 "our analysis does not cover"。
  - **不一致:** 第 388 行还称该论文 "introduced Epps-Pulley SIGReg"。事实并非如此。该论文使用的是 "LeJEPA's SIGReg",并就此引用了 LeJEPA。采用 Epps-Pulley 检验的 SIGReg 是在 LeJEPA(Balestriero & LeCun,arXiv:2511.08544,2025 年 11 月)中提出的。
  - 第 194 行为 "LeJEPA's Epps-Pulley SIGReg anti-collapse loss" 引用了 `balestriero2026prh`。它应当引用 LeJEPA,可以替换为 LeJEPA,也可以与本文并列引用。
- **修复:** 添加 LeJEPA 条目,在第 194 行和第 388 行引用它,并改写第 388 行(例如 "...proved this for whitened good-view JEPAs trained with SIGReg \citep{balestriero2025lejepa}...")。建议的条目:
```bibtex
@article{balestriero2025lejepa,
  title   = {{LeJEPA}: Provable and Scalable Self-Supervised Learning Without the Heuristics},
  author  = {Balestriero, Randall and LeCun, Yann},
  journal = {arXiv preprint arXiv:2511.08544},
  year    = {2025}
}
```
  添加条目之前,请先确认 LeJEPA 此后是否已在某个会议或期刊上发表。我只核实了 arXiv 页面:https://arxiv.org/abs/2511.08544
- **验证网址:** https://arxiv.org/abs/2610.39302

### balestriero2026platonicreasoning: 🟡 警告(bib 条目正确,但论文正文对该模型的描述不准确)

- **已检查:** arXiv 摘要页和 HTML 页面,以及 Hugging Face 上的模型卡。标题 "Platonic Reasoning: Open-World Multimodal Reasoning Without Training on Paired Data" 匹配。作者为 Randall Balestriero 和 Yann LeCun。v1 于 2026 年 11 月 30 日发布。未列出会议或期刊,因此 arXiv 条目是当前版本。
- **模型卡:** `galilai-group/platonic-jepa-wiki-bert-l` 存在。它是一个 BERT-L 模型,拥有 335M 参数,使用 LeJEPA 在 1000 万条英文维基百科句子上训练,并引用了这篇论文。这支持在 Platonic-Wiki-BERT 处引用该论文(第 246、263、487 行)。该论文也支持 "aligned vision encoders with visual-view text JEPAs"(第 388 行),因为文本 JEPA 与 DINOv2 对齐。
- **不一致:** 第 263 行称该模型 "trained to match short Wikipedia sentences against visual photographs"。实际上,正例视图是由 Qwen2.5-7B-Instruct 针对每个句子*想象出的照片的两段文字描述*。其中不涉及真实照片。建议改写为:"trained to match short Wikipedia sentences against LLM-imagined descriptions of photographs."
- **注:** 该论文的主打模型是拥有 109M 参数的 BERT-B。我们的论文使用的是 BERT-L 检查点(`-bert-l`)。这没有问题,但论文可以注明使用的是 BERT-L。
- **验证网址:** https://arxiv.org/abs/2611.41696 · https://huggingface.co/galilai-group/platonic-jepa-wiki-bert-l

### huh2024platonic: 🟢 通过

- **已检查:** PMLR 页面。标题 "Position: The Platonic Representation Hypothesis" 匹配。作者依次为 Minyoung Huh、Brian Cheung、Tongzhou Wang 和 Phillip Isola。发表于 ICML 2024(PMLR 235),arXiv ID 为 2405.07987。
- **依据:** 该论文推测不同模型和模态之间的表征会趋于一致。这支持第 76 行和第 388 行。
- **验证网址:** https://proceedings.mlr.press/v235/huh24a.html

### lecun2022path: 🟡 警告(格式)

- **已检查:** 网络搜索找到了 OpenReview PDF(id `BZ5a1r-kVsf`),以及若干 2022 年的二手来源,它们描述了 Yann LeCun 的一篇题为 "A Path Towards Autonomous Machine Intelligence" 的立场论文。OpenReview 页面本身设有机器人验证,因此我无法读取其版本或日期元数据。该论文从未在会议或期刊上发表。
- **依据:** 该论文是 JEPA 提议的源头。第 76 行为 JEPA 引用它,是恰当的。
- **差异:** 在 `@article` 上使用 `journal = {OpenReview Preprint}` 不符合标准。建议的条目:
```bibtex
@misc{lecun2022path,
  title        = {A Path Towards Autonomous Machine Intelligence},
  author       = {LeCun, Yann},
  howpublished = {OpenReview preprint, \url{https://openreview.net/forum?id=BZ5a1r-kVsf}},
  year         = {2022}
}
```
  如果样式要求,使用带 `journal = {OpenReview}` 的 `@article` 也可以接受。
- **验证网址:** https://openreview.net/forum?id=BZ5a1r-kVsf

### assran2023ijepa: 🟢 通过

- **已检查:** CVF Open Access 页面。标题匹配。8 位作者依次为 Assran、Duval、Misra、Bojanowski、Vincent、Rabbat、LeCun 和 Ballas。发表于 CVPR 2023,arXiv ID 为 2301.08243。
- **依据:** I-JEPA 是经典的图像 JEPA,适合作为第 76 行的 JEPA 引用。
- **验证网址:** https://openaccess.thecvf.com/content/CVPR2023/html/Assran_Self-Supervised_Learning_From_Images_With_a_Joint-Embedding_Predictive_Architecture_CVPR_2023_paper.html

### skenderi2024graphjepa: 🟡 警告(键中的年份与条目不符)

- **已检查:** mlanthology 和 arXiv(2309.16014)。标题 "Graph-level Representation Learning with Joint-Embedding Predictive Architectures" 匹配。作者依次为 Geri Skenderi、Hang Li、Jiliang Tang 和 Marco Cristani。于 2025 年 1 月发表在 TMLR,因此条目中的 `year = {2025}` 和 `journal = {TMLR}` 是正确的。
- **依据:** 该论文做图级别的分类和回归,并将子图编码映射到二维单位双曲线上。这支持第 385 行。该行只提到了分类,略有低估,但并不错误。
- **差异:** 键中写的是 2024,而年份是 2025。该键只是外观问题,在 PDF 中不可见;改名为 `skenderi2025graphjepa` 是可选的。任何改动都只是外观上的。
- **验证网址:** https://mlanthology.org/tmlr/2025/skenderi2025tmlr-graphlevel

### wang2025generalization: 🟢 通过

- **已检查:** PMLR 页面。标题 "Generalization Principles for Inference over Text-Attributed Graphs with Large Language Models" 匹配。作者为 Haoyu Peter Wang、Shikun Liu、Rongzhe Wei 和 Pan Li;PMLR 将第一作者列为 "Haoyu Peter Wang",因此该条目是正确的。发表于 ICML 2025(PMLR 267)。arXiv 版本(2502.11836)使用的是较早的标题。
- **依据:**
  - 该论文的 11 个 TAG 包括 Cora、CiteSeer、PubMed、WikiCS、History(BookHis)和四个 WebKB 图,其嵌入通过 Hugging Face 上的 Graph-COM 发布。这支持第 242 行和第 487 行。
  - 第 72 行为应用场景("citation discovery, recommendation, knowledge organization")引用了该论文。这只得到了松散的支持:该论文提到了推荐和学术图,但没有提到引文发现。
  - 第 242 行将 WikiCS 同时归于该论文和 Mernyei;该论文确实使用了 WikiCS。
- **验证网址:** https://proceedings.mlr.press/v267/wang25bq.html


## 第5阶段 — 参考文献验证,批次 R2

方法:每个标题都对照其 arXiv 摘要页进行了核对(标题、作者顺序,以及来自备注/journal-ref 的会议或期刊)。DBLP 的 API 阻止了自动访问(Anubis 机器人验证),因此会议或期刊信息取自 arXiv 的备注/journal-ref 字段,这些字段为全部七篇论文都给出了正式发表的会议或期刊。

### kipf2017gcn — 🟢 通过
- 标题、作者(Thomas N. Kipf、Max Welling)和 ICLR 2017:全部匹配。arXiv 页面写明 "Published as a conference paper at ICLR 2017."
- 依据:作为依赖局部邻域的标准 GNN 被引用(main.tex l.72)。正确。
- 网址:https://arxiv.org/abs/1609.02907

### hamilton2017graphsage — 🟢 通过
- 标题、作者(William L. Hamilton、Rex Ying、Jure Leskovec)和 NeurIPS(当时称 NIPS)2017:全部匹配。arXiv 页面写明 "Published in NIPS 2017."
- 依据:作为聚合邻域的 GNN 被引用(l.72),并作为 GraphSAGE-ColdStart 基线的基础被引用(l.246)。正确。
- 网址:https://arxiv.org/abs/1706.02216

### velickovic2019dgi — 🟢 通过
- 标题和全部六位作者的顺序(Veličković、Fedus、Hamilton、Liò、Bengio、Hjelm)匹配。ICLR 2019:arXiv 页面写明 "To appear at ICLR 2019." LaTeX 重音符号正确。
- 依据:作为将一张图与其被破坏的版本进行对比的图自监督学习被引用(l.76)。正确:DGI 对比真实图和被破坏(特征被打乱)的图。
- 网址:https://arxiv.org/abs/1809.10341

### zhu2020h2gcn — 🟢 通过
- 标题和全部六位作者的顺序(Zhu、Yan、Zhao、Heimann、Akoglu、Koutra)匹配。NeurIPS 2020:arXiv 页面写明 "Accepted to NeurIPS 2020."
- 依据:为在异配性条件下分离自身嵌入和邻居嵌入而被引用(l.379)。正确:这正是 H2GCN 的设计 D1。
- 网址:https://arxiv.org/abs/2006.11468

### zheng2022coldbrew — 🟢 通过
- 标题和全部六位作者的顺序(Zheng、Huang、Rao、Katariya、Wang、Subbian)匹配。ICLR 2022:arXiv 页面写明 "Published as a conference paper in ICLR 2022."
- 依据:为蒸馏教师 GNN 并为缺失邻域的节点补全结构而被引用(l.246、l.379)。总体正确。一处轻微的简化:Cold Brew 蒸馏到一个 MLP 学生模型中,并通过学生嵌入空间(而不严格是原始特征空间)中的最近邻来寻找 "virtual neighbors"。称之为 "feature-space k-NN imputation" 较为宽泛,但可以接受。
- 网址:https://arxiv.org/abs/2111.04840

### zhang2018seal — 🟢 通过
- 标题、作者(Muhan Zhang、Yixin Chen)和 NeurIPS(当时称 NIPS)2018:全部匹配。arXiv 页面写明 "Accepted by NIPS 2018."
- 依据:作为依赖局部邻域(包围子图)的链接预测被引用(l.72)。正确。
- 网址:https://arxiv.org/abs/1802.09691

### chamberlain2023buddy — 🟢 通过
- 标题和全部八位作者的顺序(Chamberlain、Shirobokov、Rossi、Frasca、Markovich、Hammerla、Bronstein、Hansmire)匹配。ICLR 2023:arXiv 的 journal-ref 写明 "The Eleventh International Conference on Learning Representations 2023 (oral)."
- 依据:为共同邻居和子图草图而被引用(l.72)。正确。
- 网址:https://arxiv.org/abs/2209.15486

### 小结
7 个 🟢 通过,0 个 🟡 警告,0 个 🔴 不通过。无需修改 BibTeX。


## 第5阶段 — 参考文献检查,批次 R3

注:DBLP 阻止了自动请求(Anubis 机器人验证),因此每个条目都对照 arXiv 摘要页、官方会议论文集或会议页面以及出版商页面进行了核对。

### thakoor2022bgrl — 🟢 通过
- 已检查:标题、全部 8 位作者的顺序(Thakoor、Tallec、Azar、Azabou、Dyer、Munos、Veličković、Valko)以及会议。arXiv 写明 "Published as a conference paper at ICLR 2022",并且有 ICLR 2022 的海报页面。
- 差异:无。
- 依据:BGRL 由一个增强视图预测另一个增强视图。"Corrupting the same node or subgraph twice" 与之相符。
- 网址:https://arxiv.org/abs/2102.06514 , https://iclr.cc/virtual/2022/poster/6390

### hou2022graphmae — 🟡 警告(引用措辞问题,不是 bib 条目问题)
- 已检查:标题和全部 7 位作者的顺序(Hou、Liu、Cen、Dong、Yang、Wang、Tang)。arXiv 备注写明 "Accepted to KDD'22"。
- 差异:bib 条目中无差异。
- 依据:main.tex l.385 将 GraphMAE 与 "generate positive views by corrupting the same node or subgraph twice" 的方法归为一类。GraphMAE 只对节点特征做一次掩码,并用 GNN 解码器重建它们。它并不构造两个被破坏的视图。建议使用类似 "generate views or reconstruction targets by corrupting the input graph" 的措辞。
- 网址:https://arxiv.org/abs/2205.10803

### li2023maskgae — 🟡 警告(引用措辞问题,不是 bib 条目问题)
- 已检查:标题和全部 9 位作者的顺序(Li、Wu、Sun、Chen、Tian、Zhu、Meng、Zheng、Wang)。arXiv 备注写明 "KDD 2023 research track",ACM DOI 为 10.1145/3580305.3599546。
- 差异:bib 条目中无差异。
- 依据:MaskGAE 对边只做一次掩码,并从可见结构中重建它们。与 GraphMAE 一样,它不会把输入破坏两次得到两个视图。不过它在理论上确实将掩码图建模与对比学习联系起来,因此这样归类是站得住脚的,但 l.385 的措辞比较宽泛。
- 网址:https://arxiv.org/abs/2205.10053

### haochen2021spectral — 🟢 通过
- 已检查:标题和作者(HaoChen、Wei、Gaidon、Ma)。它是 NeurIPS 2021 的 oral 论文。
- 差异:无。
- 依据:该论文提出了增强图和谱对比损失。这与 "spectral contrastive analysis of augmentation graphs" 相符。
- 网址:https://neurips.cc/virtual/2021/poster/28345 , https://arxiv.org/abs/2106.04156

### bardes2022vicreg — 🟢 通过
- 已检查:标题和作者(Bardes、Ponce、LeCun)。它有 ICLR 2022 的海报页面。
- 差异:无。在某些版本中官方标题将 "For" 大写,这无关紧要。
- 依据:VICReg 不使用负样本对(方差和协方差正则化)。这与 "free of negatives" 相符。
- 网址:https://iclr.cc/virtual/2022/poster/6481 , https://arxiv.org/abs/2105.04906

### qin2013regularized — 🟢 通过
- 已检查:标题和作者(Tai Qin、Karl Rohe)。它发表于 NeurIPS 2013(当时称 NIPS,Advances in NeurIPS 26)论文集,并以 1309.4111 收录于 arXiv。
- 差异:无。对于 2013 年的论文使用 "NeurIPS" 是公认的追溯名称。
- 依据:该论文使用正则化拉普拉斯矩阵 D_τ^{-1/2} A D_τ^{-1/2},其中 D_τ = D + τI,并建议默认取 τ = 平均度。这与 main.tex l.191 相符。main.tex 使用的是观察到的*正*度的均值,这是一个轻微的变体,并不构成不一致。
- 网址:https://proceedings.neurips.cc/paper/2013/hash/0ed9422357395a0d4879191c66f4faa2-Abstract.html

### schonemann1966procrustes — 🟢 通过
- 已检查:标题和作者(Peter H. Schönemann)。它发表于 Psychometrika 31(1):1–10,1966,DOI 为 10.1007/BF02289451。
- 差异:无。添加卷号或 DOI 是可选的,此处的格式惯例省略了它们。
- 依据:这是经典的正交 Procrustes 最小二乘解。将其引用为 "Stiefel/orthogonal Procrustes" 是正确的。main.tex 所列出的假设(各向同性协方差、m ≫ d)是该论文自己对此方法的批评,并未归于 Schönemann。
- 网址:https://doi.org/10.1007/BF02289451 , https://ideas.repec.org/a/spr/psycho/v31y1966i1p1-10.html

### 小结
🟢 5 个通过 · 🟡 2 个警告(GraphMAE 和 MaskGAE:main.tex l.385 上的 "corrupting … twice" 描述不适用于掩码自编码器;bib 条目是正确的) · 🔴 0 个不通过


## 第5阶段 — 参考文献检查,批次 R4

小结:🟢 通过 4 · 🟡 警告 3 · 🔴 不通过 0

---

### epps1983normality — 🟢 通过
- 已检查:标题、作者(Thomas W. Epps、Lawrence B. Pulley)、Biometrika 1983(第 70 卷第 3 期,pp. 723–726),依据的是二手参考文献列表(arXiv:1605.06293、arXiv:2106.13962)。未获取 OUP 页面本身。
- 差异:无。
- 用途(main.tex l.194):作为 SIGReg 所用的 Epps–Pulley 检验被引用。这是该统计量的出处(经验特征函数对高斯特征函数,采用高斯权重),因此用法正确。
- 可选:添加 `doi = {10.1093/biomet/70.3.723}`。
- 网址:https://doi.org/10.1093/biomet/70.3.723(由 https://arxiv.org/abs/2106.13962 佐证)

### yu2015daviskahan — 🟡 警告(未被引用)
- 已检查:标题 "A useful variant of the Davis–Kahan theorem for statisticians",作者 Yi Yu、Tengyao Wang、Richard J. Samworth,Biometrika 2015,102(2):315–323,DOI 10.1093/biomet/asv008(RePEc 和 arXiv:1405.0680)。
- 差异:元数据是正确的,但 paper/ 下的任何 .tex 文件中都**没有 `\cite{yu2015daviskahan}`**,并且从未提及 "Davis–Kahan"。在 natbib/BibTeX 下,它根本不会出现在参考文献列表中。要么在证明使用子空间扰动界的地方引用它(例如对齐定理的证明),要么将其从 bib 中删除。
- 网址:https://ideas.repec.org/a/oup/biomet/v102y2015i2p315-323..html · https://arxiv.org/abs/1405.0680

### golub1979gcv — 🟢 通过
- 已检查:标题、作者(Gene H. Golub、Michael Heath、Grace Wahba)、Technometrics 21(2):215–223,1979。
- 差异:无。
- 用途(l.214):用 GCV 选择岭惩罚项,这恰好是该论文所提出的。
- 网址:https://researchr.org/publication/GolubHeathG.Wahba1979/bibtex · https://sites.stat.washington.edu/courses/stat527/s13/readings/golubetal79.pdf

### liu2019roberta — 🟢 通过
- 在 arXiv 摘要页上检查:标题、全部 10 位作者的顺序(Liu、Ott、Goyal、Du、Joshi、Chen、Levy、Lewis、Zettlemoyer、Stoyanov),2019 年。没有 journal-ref 或备注指明会议或期刊,通常将其作为 arXiv 预印本引用。
- 差异:无。
- 用途(l.246):冻结的文本编码器。恰当。
- 网址:https://arxiv.org/abs/1907.11692

### reimers2019sbert — 🟡 警告(会议字符串)
- 在 ACL Anthology(D19-1410)中检查:标题、作者(Nils Reimers、Iryna Gurevych)、EMNLP-IJCNLP 2019,香港。
- 差异:该会议是联合举办的 EMNLP-IJCNLP 2019。`EMNLP` 是可以接受的简写;修改是可选的。
- 用途(l.246):冻结的文本编码器。恰当。
- 建议(可选):
```bibtex
@inproceedings{reimers2019sbert,
  title     = {Sentence-{BERT}: Sentence Embeddings using Siamese {BERT}-Networks},
  author    = {Reimers, Nils and Gurevych, Iryna},
  booktitle = {EMNLP-IJCNLP},
  year      = {2019}
}
```
- 网址:https://aclanthology.org/D19-1410

### behnamghader2024llm2vec — 🟢 通过
- 在 arXiv 2404.05961(备注:"Accepted to COLM 2024")和 ServiceNow 研究页面(COLM 2024)上检查:标题、全部 6 位作者的顺序(BehnamGhader、Adlakha、Mosbach、Bahdanau、Chapados、Reddy)。
- 差异:无。该条目已经是 @inproceedings,booktitle 为 COLM,2024 年。OpenReview 页面被浏览器验证拦截,因此未用其确认。
- 用途(l.246):基于 LLM 的冻结编码器(4096 维,与 LLaMA/Mistral-7B 骨干网络相匹配)。恰当。
- 网址:https://arxiv.org/abs/2404.05961 · https://www.servicenow.com/research/publication/parishad-behnamghader-llm2-colm2024.html

### mernyei2020wikics — 🟡 警告(未给出研讨会信息)
- 在 arXiv 摘要页上检查:标题、作者(Péter Mernyei、Cătălina Cangea),2020 年。arXiv 备注写明 "Graph Representation Learning and Beyond workshop (ICML 2020)"。v2(2022 年 1 月)修正了部分报告的指标。没有 journal-ref。
- 差异:bib 仅将其列为 arXiv 预印本。它曾在 ICML 2020 GRL+ 研讨会上展示,该研讨会为非存档性质,因此保留 arXiv 是可以接受的。一个可选的更新:
```bibtex
@inproceedings{mernyei2020wikics,
  title     = {Wiki-{CS}: A {Wikipedia}-Based Benchmark for Graph Neural Networks},
  author    = {Mernyei, P\'eter and Cangea, C\u{a}t\u{a}lina},
  booktitle = {ICML Workshop on Graph Representation Learning and Beyond (GRL+)},
  year      = {2020}
}
```
- 用途(l.242):WikiCS 数据集的出处。恰当。注意原论文报告的平均度为 36.94。本文的 "mean observed degree 25.1" 针对的是观察到的划分,因此并无冲突,但请确保文中写明 "observed"(确实写了)。
- 网址:https://arxiv.org/abs/2007.02901


## 第5阶段 — 参考文献验证,批次 R5

### platonov2023critical — 🟢 通过
- 已检查:标题、全部五位作者的顺序(Platonov、Kuznedelev、Diskin、Babenko、Prokhorenkova)和年份与 arXiv 2302.11640 相符。ICLR 2023 海报页面确认了会议。
- 差异:无。bib 标题为标题式大小写,而 arXiv 使用句首大写;两者均可。
- 依据:为 Amazon-ratings 和 Roman-empire 而被引用,这两个数据集由该论文提出,因此引用是合适的。同一句话还列出了 Wisconsin、Cornell 和 Texas。这些数据集来自 Pei 等 2020(Geom-GCN),而非该论文。可选:也为它们引用 Geom-GCN(次要问题,不计为不通过)。
- 网址:https://iclr.cc/virtual/2023/poster/11466 · https://arxiv.org/abs/2302.11640

### peyre2016gromov — 🟢 通过
- 已检查:标题、作者(Peyré、Cuturi、Solomon)和 ICML 2016(PMLR 48:2664–2672)与 PMLR 页面相符。
- 差异:无。
- 依据:为熵正则化 Gromov-Wasserstein 而被引用。该论文定义了一种熵正则化的 GW,并用迭代算法求解,因此引用是合适的。
- 网址:https://proceedings.mlr.press/v48/peyre16.html

### davis1970rotation — 🟢 通过
- 已检查:标题 "The Rotation of Eigenvectors by a Perturbation. III"、作者(Chandler Davis、W. M. Kahan)、会议或期刊(SIAM J. Numer. Anal. 7(1):1–46,1970)以及 DOI 10.1137/0707001,来自 Scilit/MaRDI。
- 差异:无。添加卷号、页码或 DOI 是可选的。
- 依据:为 sin Θ 定理而被引用。这篇论文是 Davis–Kahan sin Θ 定理的原始出处,因此引用是合适的。
- 网址:https://doi.org/10.1137/0707001 · https://scilit.com/publications/21df6ee3af266e874be3f47562bd2183

### perozzi2014deepwalk — 🟢 通过
- 已检查:标题、作者(Perozzi、Al-Rfou、Skiena)和 KDD 2014(pp. 701–710)相符。arXiv 1403.6652。
- 差异:无。
- 依据:作为基于随机游走的节点嵌入方法被引用,这是准确的。
- 网址:https://arxiv.org/abs/1403.6652

### tang2015line — 🟢 通过
- 已检查:标题和全部六位作者的顺序(Tang、Qu、Wang、Zhang、Yan、Mei)与 arXiv 1503.03578 相符。arXiv 备注写明 "WWW 2015",DOI 为 10.1145/2736277.2741093。
- 差异:无。
- 依据:作为与 DeepWalk 和 node2vec 并列的节点嵌入方法被引用。LINE 通过边采样从一阶和二阶邻近性中学习,而不是从随机游走中学习,但将其归入 "random-walk node embeddings" 是常见且可以接受的(次要的措辞问题,无需修改)。
- 网址:https://arxiv.org/abs/1503.03578

### grover2016node2vec — 🟢 通过
- 已检查:标题、作者(Grover、Leskovec)和 KDD 2016 与 arXiv 1607.00653 及 SNAP 项目页面相符。
- 差异:无。
- 依据:作为有偏随机游走嵌入方法被引用,这是准确的。
- 网址:https://arxiv.org/abs/1607.00653 · https://snap.stanford.edu/node2vec

### belkin2003laplacian — 🟢 通过
- 已检查:标题、作者(Belkin、Niyogi)以及 Neural Computation 15(6):1373–1396,2003 年 6 月,相符。
- 差异:无。
- 依据:为谱嵌入而被引用,这是准确的。
- 网址:https://cir.nii.ac.jp/crid/1362262945698893568?lang=en

### 小结
7 个通过,0 个警告,0 个不通过。一项可选修复:为 Wisconsin、Cornell 和 Texas 添加 Geom-GCN 引用(Pei 等,ICLR 2020)。


## 第5阶段:参考文献检查,批次 R6

来源:Semantic Scholar 标题匹配 API、arXiv 导出 API、网络搜索(ICLR 和 KDD 页面)。DBLP 拒绝了自动访问(Anubis 机器人拦截),因此下面的 DBLP 键来自 Semantic Scholar 的 externalIds。

### gasteiger2019appnp — 🟢 通过
- 标题、作者(Klicpera、Bojchevski、Günnemann,按此顺序)和会议全部匹配。Semantic Scholar 列出 ICLR,DBLP 键为 conf/iclr/KlicperaBG19。arXiv 1810.05997,因此是 ICLR 2019。
- 注:键中写的是 "gasteiger",但该论文是以 "Klicpera"(该作者当时的姓名)发表的。bib 的作者字段按原样书写是正确的。无需修改。
- 为个性化 PageRank 传播而被引用:有依据(APPNP)。
- 网址:https://arxiv.org/abs/1810.05997(DBLP conf/iclr/KlicperaBG19)

### chien2022giant — 🟢 通过
- 标题匹配(官方标题写作 "Multi-scale",而 bib 中为 "Multi-Scale",只是大小写不同)。7 位作者的顺序匹配:Chien、Chang、Hsieh、Yu、Zhang、Milenkovic、Dhillon。会议为 ICLR 2022(DBLP conf/iclr/ChienCHYZMD22,arXiv 2111.00064)。
- 为在图信号上微调文本编码器而被引用:有依据(GIANT 用邻域预测训练语言模型)。
- 网址:https://arxiv.org/abs/2111.00064

### zhao2023glem — 🟢 通过
- 标题匹配。根据 arXiv 2210.14709,8 位作者的顺序匹配:Zhao、Qu、Li、Yan、Liu、Li、Xie、Tang。根据 iclr.cc 海报和 oral 页面以及 arXiv 备注,发表于 ICLR 2023(oral,前 5% 的 notable)。
- 为在文本属性图上训练 LM–GNN 而被引用:有依据(变分 EM 在 LM 和 GNN 之间交替)。
- 网址:https://iclr.cc/virtual/2023/poster/11365 ; https://arxiv.org/abs/2210.14709

### he2024tape — 🟢 通过
- 标题匹配。6 位作者的顺序匹配:He、Bresson、Laurent、Perold、LeCun、Hooi。会议为 ICLR 2024(DBLP conf/iclr/HeB0PLH24,arXiv 2305.19523)。
- 为向节点文本添加 LM 解释而被引用:有依据。
- 网址:https://arxiv.org/abs/2305.19523

### liu2024ofa — 🟢 通过
- 标题匹配。7 位作者的顺序与 arXiv 2310.00149 匹配:Hao Liu、Jiarui Feng、Lecheng Kong、Ningyue Liang、Dacheng Tao、Yixin Chen、Muhan Zhang。Semantic Scholar 给出的是 "Ning Liang",但 arXiv 为 "Ningyue Liang",bib 使用的正是后者。Semantic Scholar 将会议列为 ICLR,这与一篇 2023 年 9 月的 arXiv 论文发表于 ICLR 2024 相符。
- 为跨任务、基于编码文本的单一图模型而被引用:有依据。
- 网址:https://arxiv.org/abs/2310.00149

### volkovs2017dropoutnet — 🟢 通过
- 标题和作者匹配(Volkovs、Yu、Poutanen)。会议为 NeurIPS 2017(DBLP conf/nips/VolkovsYP17)。
- 为经训练可替代缺失交互的内容特征而被引用:有依据(在冷启动的偏好输入上使用输入 dropout)。
- 网址:https://api.semanticscholar.org/CorpusID:5797051(DBLP conf/nips/VolkovsYP17)

### ying2018pinsage — 🟢 通过
- 标题匹配。6 位作者的顺序与 arXiv 1806.01973 匹配:Ying、He、Chen、Eksombatchai、Hamilton、Leskovec。发表于 KDD 2018(DOI 10.1145/3219819.3219890)。
- 为用于推荐的、基于内容特征的图卷积而被引用:有依据(PinSage 使用 pin 的视觉和文本特征)。
- 网址:https://arxiv.org/abs/1806.01973 ; https://doi.org/10.1145/3219819.3219890

### 小结
7 个 🟢 通过,0 个 🟡 警告,0 个 🔴 不通过。无需修改 BibTeX。


## 第5阶段 — 参考文献验证,批次 R7

小结:🟢 8 个通过 · 🟡 1 个警告 · 🔴 0 个不通过

---

### huang2013dssm — 🟢 通过
- 已检查:标题、6 位作者的顺序(Huang、He、Gao、Deng、Acero、Heck)、CIKM 2013。全部匹配。
- 被引用于:在观察到的边上训练的双塔文本模型(相关工作,l.379)。DSSM 用两个在点击日志数据上训练的编码器将查询和文档映射到共享空间,因此引用是合适的。
- 网址:https://www.microsoft.com/en-us/research/publication/learning-deep-structured-semantic-models-for-web-search-using-clickthrough-data/

### yi2019sampling — 🟢 通过
- 已检查:标题、9 位作者的顺序(Yi、Yang、Hong、Cheng、Heldt、Kumthekar、Zhao、Wei、Chi)、RecSys 2019。全部匹配。
- 被引用于:双塔检索模型(l.379)。这是 YouTube 使用批内负样本和采样偏差校正的双塔检索背后的论文,因此引用是合适的。
- 网址:https://research.google/pubs/pub48840/

### li2023evaluating — 🟢 通过
- 已检查:标题、8 位作者的顺序(Li、Shomer、Mao、Zeng、Ma、Shah、Tang、Yin)、NeurIPS 2023 Datasets and Benchmarks Track(已在论文集页面上确认)。
- 可选的格式问题:booktitle "NeurIPS Datasets and Benchmarks Track" 是正确的。只有当你希望每个 booktitle 都是单纯的会议缩写时,才将其缩短为 `NeurIPS`。
- 被引用于:"random negatives can make the task easy"(l.379)。该论文将简单负样本列为一个陷阱,并提出了 HeaRT 困难负样本,因此引用是合适的。
- 网址:https://proceedings.neurips.cc/paper_files/paper/2023/hash/0be50b4590f1c5fdf4c8feddd63c4f67-Abstract-Datasets_and_Benchmarks.html

### chen2020simclr — 🟢 通过
- 已检查:标题、4 位作者(Chen、Kornblith、Norouzi、Hinton)、ICML 2020(PMLR 119)。全部匹配。
- 被引用于:对比式图像自监督学习(l.385)。相符。
- 网址:https://proceedings.mlr.press/v119/chen20j.html

### grill2020byol — 🟢 通过
- 已检查:标题、按论文集顺序的全部 14 位作者(Grill、Strub、Altché、Tallec、Richemond、Buchatskaya、Doersch、Avila Pires、Guo、Gheshlaghi Azar、Piot、Kavukcuoglu、Munos、Valko)、NeurIPS 2020。全部匹配。
- 被引用于:不使用负样本的图像自监督学习(l.385)。相符。
- 网址:https://papers.nips.cc/paper/2020/hash/f3ada80d5c4ee70142b17b8192b2958e-Abstract.html

### zbontar2021barlow — 🟢 通过
- 已检查:标题、5 位作者(Zbontar、Jing、Misra、LeCun、Deny)、ICML 2021(PMLR 139)。全部匹配。
- 被引用于:不使用负样本的图像自监督学习(l.385)。相符。
- 网址:https://proceedings.mlr.press/v139/zbontar21a.html

### hao2020deal — 🟢 通过
- 已检查:标题、5 位作者的顺序(Hao、Cao、Fang、Xie、Wang)、IJCAI 2020(主会场,DOI 10.24963/ijcai.2020/168)。全部匹配。
- 被引用于:DEAL,它带有属性编码器和结构编码器,经对齐后为仅有属性的新节点的链接打分(l.76、286、379)。这与该论文自己的描述相符。
- 网址:https://www.ijcai.org/Proceedings/2020/168

### samy2025leap — 🟡 警告(已正式发表;arXiv 条目已过时)
- 已检查:arXiv 2503.03331 存在。作者 Ahmed E. Samy、Zekarias T. Kefato 和 Šarūnas Girdzijauskas 相符。
- **正式发表的版本:** "Leap: Inductive Link Prediction via Learnable Topology Augmentation",载于 *Machine Learning, Optimization, and Data Science, 10th International Conference, LOD 2024*(意大利 Castiglione della Pescaia,2024 年 9 月 22–25 日),Revised Selected Papers Part I,LNCS,pp. 448–463,Springer。2025 年 3 月 4 日上线;DOI 10.1007/978-3-031-82481-4_31。已通过 Crossref 和 arXiv 备注字段确认("published in Machine Learning, Optimization, and Data Science, Springer Nature Switzerland")。
- 次要:正式发表的标题写作 "Leap",而非 "LEAP"。方法名保留 `{LEAP}` 是可以的。
- 被引用于:一种归纳式冷启动链接预测 GNN,通过学习得到的边权重将新节点与锚节点相连(l.87、290、500)。这与摘要相符("learnable augmentation ... learning edge weights between anchor nodes selected from the graph and new nodes")。摘要和 README 都没有提到 PageRank,而我无法获取全文,因此无法核实锚节点由 PageRank 选择这一说法。论文称其来自已发布的代码,这是合理的。
- 建议的 BibTeX(论文集于 2025 年出版,会议于 2024 年举行;如果你更倾向于使用会议年份,请用 `year = {2024}`):
```bibtex
@inproceedings{samy2025leap,
  title     = {{LEAP}: Inductive Link Prediction via Learnable Topology Augmentation},
  author    = {Samy, Ahmed E. and Kefato, Zekarias T. and Girdzijauskas, {\v{S}}ar{\=u}nas},
  booktitle = {LOD},
  year      = {2025}
}
```
- 网址:https://doi.org/10.1007/978-3-031-82481-4_31 · https://arxiv.org/abs/2503.03331

### hu2020ogb — 🟢 通过
- 已检查:标题、8 位作者的顺序(Hu、Fey、Zitnik、Dong、Ren、Liu、Catasta、Leskovec)、NeurIPS 2020。全部匹配。
- 被引用于:ogbn-arxiv 数据集(l.296)。OGB 提出了 ogbn-arxiv,其节点带有发表年份,因此它支持按时间顺序的划分。相符。
- 网址:https://neurips.cc/virtual/2020/poster/16995(arXiv 2005.00687)


