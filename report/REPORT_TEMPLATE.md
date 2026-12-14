# BDA End-Semester Project Report — Problem P8: Web Page Ranking (PageRank)

**Group Members (4):**
1. **Member 1 (Tech Lead):** Architecture, Docker Cluster, Java MapReduce (`DegreeCountDriver`, `PageRankDriver`), Pipeline Integration
2. **Member 2 (Data Eng):** Data Preparation (`web-Google`), HDFS Operations (`fsck`, Replication, Block Size), Apache Pig
3. **Member 3 (DW & Validation):** Apache Hive (External, Managed, Partitioned, ORC, Joins), NetworkX 10K Validation, Scale Benchmarks
4. **Member 4 (Viz & UI):** Matplotlib Report Charts, Stitch Interactive Analytics Dashboard (`SlatePulse`), Final Report

---

## 1. Dataset Citation & Preprocessing
- **Source:** Stanford Network Analysis Project (SNAP) — `web-Google` (`https://snap.stanford.edu/data/web-Google.html`), Leskovec, J., Lang, K. J., Dasgupta, A., & Mahoney, M. W. (2009), *Community Structure in Large Networks*, Internet Mathematics.
- **Verified Full Graph Scale (from `output/summary/degree_distribution.csv`):** **875,713** nodes, **5,105,039** directed edges across **706** distinct degree bins.
- **Preprocessing (`data/download_and_prepare.py`):** Stripped `#` comment header lines into tab-separated `from_node \t to_node` format (`web-Google.txt`, `70,274,887` bytes) and generated a deterministic 10,000-node induced BFS subgraph (`data/sample/web-Google-10k.txt`, `929,362` bytes in HDFS).

## 2. HDFS Setup & Verification
Verified from `hdfs/evidence/fsck_output.txt`, `hdfs/evidence/replication_change.txt`, and `hdfs/evidence/blocksize_64m.txt`:

| HDFS Path | Size | Block Size | Replication | fsck Verification |
| --- | --- | --- | --- | --- |
| `/bda/p8/raw/full/web-Google.txt` | 70,274,887 B | 128 MB (134,217,728 B) | 1 | 1 block (`OK`) |
| `/bda/p8/raw/sample/web-Google-10k.txt` | 929,362 B | 128 MB (134,217,728 B) | 1 -> 2 (`setrep -w 2`) | 1 block, `Live_repl=2` (`OK`) |
| `/bda/p8/raw/blocksize_test/web-Google-64m.txt` | 70,274,887 B | 64 MB (`-D dfs.blocksize=67108864`) | 1 | 2 blocks: `67,108,864 B` + `3,166,023 B` (`OK`) |

- **Cluster Health (`hdfs fsck /bda/p8/raw -files -blocks -locations`):** `HEALTHY`, `2` live DataNodes, `4` total validated blocks, `0` missing/corrupt/under-replicated blocks, `46 ms` scan.
- *(Attach terminal/NameNode UI screenshots of `hdfs dfs -mkdir`, `hdfs dfs -setrep -w 2`, `64MB` blocksize upload, and `fsck` output.)*

## 3. Java MapReduce (Degrees & Iterative PageRank)
- **Job 1 (`DegreeCountDriver`):** Uses `DegreeCombiner` for map-side `(in, out)` aggregation, `NodeHashPartitioner` for uniform reducer distribution, and Hadoop Counters (`EDGES_TOTAL`, `NODES_TOTAL`, `DANGLING_NODES`, `COMMENT_LINES`, `MALFORMED_LINES`).
- **Job 2 (`PageRankDriver`):** Executes `Init -> Normalize -> Iterate (d = 0.85, 10 iterations) -> Descending Sort`, redistributing dangling-node rank mass uniformly (`d * danglingMass / N`) and tracking `L1_DELTA_SCALED` and `DANGLING_MASS_SCALED` counters.
- **Verified Cluster Combiner Efficiency (`mapreduce/evidence/mr_counters_and_logs.txt`):** 10K sample `DegreeCombiner` reduced shuffle records from `135,332` to `10,000` (**92.61%** reduction); full `web-Google` reduced shuffle records from `11,765,430` to `2,431,065` (**79.34%** reduction).
- **PageRank Conservation (`DEC-007`):** 10 iterations produced **875,713** positive PageRank scores summing to **0.999998720**.
- *(Attach YARN ResourceManager / MapReduce HistoryServer UI screenshots if required for viva.)*

## 4. Apache Pig & Apache Hive Analytics
- **Apache Pig (`pig/degree_analysis.pig`):** Implemented 9 Pig operators (`LOAD`, `FILTER`, `DISTINCT`, `GROUP`, `FOREACH`, `JOIN` FULL OUTER, `ORDER`, `LIMIT`, `SPLIT`) plus built-in `COUNT` and `LOG10`. Verified across 123 sample degree bins and 706 full degree bins (`DEC-007`), exporting `degree_distribution.csv`, `top20_indegree.csv`, and `top20_outdegree.csv`.
- **Apache Hive (`hive/p8_analytics.hql`, `hive/evidence/hive_outputs.txt`):** Executed External (`edges_raw_ext`), Managed (`edges_managed`), SNAPPY ORC (`edges_orc`), Partitioned (`node_degrees_part` with `dataset_scope=full` and `sample`), and JOIN/GROUP BY queries. SNAPPY ORC reduced storage from **70,274,887 bytes** (`67.0 M`) to **31,408,072 bytes** (`30.0 M`) — a **55.31%** compression savings across `5,105,039` rows.

## 5. Answers to P8 Questions (Backed by Pipeline Outputs)

### Q1. Which 20 pages have the highest PageRank? Are they the same as the top in-degree pages?
- **Overlap between Top-20 PageRank and Top-20 In-Degree:** **15/20** nodes appear in both lists.

| PR Rank | Node ID | PageRank | In-Degree | Out-Degree | In Top-20 In-Deg? |
| --- | --- | --- | --- | --- | --- |
| 1 | `597621` | 9.225782e-04 | 5,354 | 22 | Yes |
| 2 | `41909` | 9.156086e-04 | 4,219 | 10 | Yes |
| 3 | `163075` | 9.130323e-04 | 4,731 | 36 | Yes |
| 4 | `537039` | 8.996875e-04 | 6,326 | 27 | Yes |
| 5 | `384666` | 7.809534e-04 | 4,010 | 20 | Yes |
| 6 | `504140` | 7.645930e-04 | 5,271 | 19 | Yes |
| 7 | `486980` | 7.429783e-04 | 3,908 | 6 | No |
| 8 | `605856` | 7.319424e-04 | 4,550 | 22 | Yes |
| 9 | `558791` | 7.219381e-04 | 4,206 | 22 | Yes |
| 10 | `551829` | 7.187710e-04 | 4,220 | 13 | Yes |
| 11 | `32163` | 7.144710e-04 | 5,097 | 32 | Yes |
| 12 | `765334` | 6.741626e-04 | 4,015 | 4 | Yes |
| 13 | `751384` | 6.724803e-04 | 5,182 | 68 | Yes |
| 14 | `425770` | 6.270538e-04 | 3,940 | 28 | No |
| 15 | `908351` | 6.211819e-04 | 3,810 | 24 | No |
| 16 | `173976` | 6.191638e-04 | 3,988 | 26 | Yes |
| 17 | `7314` | 6.055629e-04 | 3,154 | 19 | No |
| 18 | `885605` | 6.031849e-04 | 4,847 | 0 | Yes |
| 19 | `213432` | 6.010808e-04 | 4,084 | 18 | Yes |
| 20 | `691633` | 5.896012e-04 | 2,877 | 15 | No |

- **Why They Differ:** Only **15/20** pages overlap. Node `537039` has the highest raw In-Degree (`6,326`), but ranks #4 in PageRank (`8.996875e-04`), behind `597621` (`5,354` in-links, PageRank `9.225782e-04`), `41909`, and `163075`. Pages `486980`, `425770`, `908351`, `7314`, `691633` enter Top-20 PageRank because backlinks from high-rank, low-out-degree authorities transfer more rank than thousands of links from low-rank hubs.

![Top 20 PageRank vs In-Degree](../viz/charts/03_top20_pagerank.png)


- **Top Out-Degree Hub (`output/summary/top20_outdegree.csv`):** Highest out-degree page is node `506742` with `456` outgoing links.

### Q2. How many pages have no outgoing links?
- **Hive Q2 Result (`output/summary/dangling_summary.json`):** **136,259** pages have `out_degree = 0` out of **875,713** total pages (**15.5598%**).
- **Algorithmic Impact:** Without redistributing this dangling mass (`d * danglingMass / N`) on every MapReduce iteration, ~15.56% of graph probability mass would leak per step.

### Q3. What does the degree distribution look like?
- **Heavy-Tailed / Power-Law Distribution (`output/summary/degree_distribution.csv`):** Across **875,713** nodes and **5,105,039** edges (`706` degree bins): **161,168** nodes (18.40%) have `in_degree = 0`, **286,895** nodes (32.76%) have `in_degree = 1`, while the maximum in-degree reaches **6,326** (node `537039`) and maximum out-degree reaches **456** (node `506742`).

![SNAP web-Google Degree Distribution Log-Log](../viz/charts/01_degree_distribution_loglog.png)

### Q4. How quickly does PageRank settle (change per iteration)?

| Iteration | L1 Delta | Dangling Mass | Duration |
| --- | --- | --- | --- |
| 1 | 0.876853786 | 0.114895430 | 80.855 s |
| 2 | 0.358652921 | 0.091950669 | 81.833 s |
| 3 | 0.170579018 | 0.084028474 | 82.280 s |
| 4 | 0.091528918 | 0.081425852 | 81.124 s |
| 5 | 0.054972491 | 0.079705309 | 79.214 s |
| 6 | 0.036756192 | 0.078931764 | 82.296 s |
| 7 | 0.026013967 | 0.078254513 | 78.680 s |
| 8 | 0.019323796 | 0.077888900 | 86.254 s |
| 9 | 0.014549446 | 0.077552525 | 80.656 s |
| 10 | 0.011258618 | 0.077348378 | 83.065 s |

- **Convergence Rate:** L1 delta dropped by **77.88x** from Iteration 1 (`0.876854`) to Iteration 10 (`0.011259`), totaling **816.26 s** across 10 MapReduce iterations.

![PageRank Convergence](../viz/charts/02_pagerank_convergence.png)

### Q5. 10,000-Node Sample: MapReduce vs Python `networkx` Comparison
- **Validation Metrics (`output/summary/networkx_validation.json`):** Nodes compared = **10,000**, Edges = **67,666**, Spearman $\rho$ = **0.999890**, Pearson $r$ = **0.999596**, L1 error = **0.019841**, Top-20 overlap = **20/20**.

![NetworkX 10K Validation](../viz/charts/05_networkx_validation.png)

## 6. Scale Test (10K Sample vs Full Dataset)

| Dataset Scope | DegreeCount Job | PageRank (10 Iter) | Total Runtime |
| --- | --- | --- | --- |
| 10K BFS Sample | 23 s | 267 s | 290 s |
| Full `web-Google` (5.1M edges) | 39 s | 528 s | 567 s |

| Hadoop Counter | 10K BFS Sample | Full web-Google |
| --- | --- | --- |
| `EDGES_TOTAL` | 67,666 | 5,105,039 |
| `NODES_TOTAL` | 10,000 | 875,713 |
| `DANGLING_NODES` | 1,763 | 136,259 |
| `Map input records` | 67,666 | 5,105,039 |
| `Reduce output records` | 10,000 | 875,713 |

![Scale Benchmark](../viz/charts/04_scale_benchmark.png)
