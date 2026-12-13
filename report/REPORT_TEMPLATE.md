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
- **Verified Upstream Local MR Run (`docs/DECISION_LOG.md` DEC-007):** 10 iterations produced **875,713** positive PageRank scores summing to **0.999998720**, with all 20 nodes in `top20_indegree.csv` enriched with their exact PageRank scores.
- *(Attach YARN ResourceManager / MapReduce HistoryServer screenshots and Counter tables once cluster run evidence is captured.)*

## 4. Apache Pig & Apache Hive Analytics
- **Apache Pig (`pig/degree_analysis.pig`):** Implemented 9 Pig operators (`LOAD`, `FILTER`, `DISTINCT`, `GROUP`, `FOREACH`, `JOIN` FULL OUTER, `ORDER`, `LIMIT`, `SPLIT`) plus built-in `COUNT` and `LOG10`. Verified across 123 sample degree bins and 706 full degree bins (`DEC-007`), exporting `degree_distribution.csv`, `top20_indegree.csv`, and `top20_outdegree.csv`.
- **Apache Hive (`hive/p8_analytics.hql`):** DDL defines External (`edges_raw_ext`), Managed (`edges_managed`), SNAPPY ORC (`edges_orc`), Partitioned (`node_degrees_part`), and JOIN/GROUP BY queries. *(Pending `hive/evidence/hive_outputs.txt` & Beeline screenshots from Member 3.)*

## 5. Answers to P8 Questions (Backed by Pipeline Outputs)

### Q1. Which 20 pages have the highest PageRank? Are they the same as the top in-degree pages?
- **Status:** `output/summary/top20_pagerank.csv` is pending from Member 1/3. Below is the verified Top-20 In-Degree table from `output/summary/top20_indegree.csv` (Pig + local MapReduce PageRank scores):

| In-Deg Rank | Node ID | In-Degree | Out-Degree | PageRank (Local MR) |
| --- | --- | --- | --- | --- |
| 1 | `537039` | 6,326 | 27 | 8.996875e-04 |
| 2 | `597621` | 5,354 | 22 | 9.225782e-04 |
| 3 | `504140` | 5,271 | 19 | 7.645930e-04 |
| 4 | `751384` | 5,182 | 68 | 6.724803e-04 |
| 5 | `32163` | 5,097 | 32 | 7.144710e-04 |
| 6 | `885605` | 4,847 | 0 | 6.031849e-04 |
| 7 | `163075` | 4,731 | 36 | 9.130323e-04 |
| 8 | `819223` | 4,620 | 17 | 5.840920e-04 |
| 9 | `605856` | 4,550 | 22 | 7.319424e-04 |
| 10 | `828963` | 4,484 | 7 | 5.599052e-04 |
| 11 | `551829` | 4,220 | 13 | 7.187710e-04 |
| 12 | `41909` | 4,219 | 10 | 9.156086e-04 |
| 13 | `558791` | 4,206 | 22 | 7.219381e-04 |
| 14 | `459074` | 4,187 | 23 | 5.635103e-04 |
| 15 | `407610` | 4,180 | 26 | 5.789350e-04 |
| 16 | `213432` | 4,084 | 18 | 6.010808e-04 |
| 17 | `765334` | 4,015 | 4 | 6.741626e-04 |
| 18 | `384666` | 4,010 | 20 | 7.809534e-04 |
| 19 | `173976` | 3,988 | 26 | 6.191638e-04 |
| 20 | `687325` | 3,956 | 14 | 5.511631e-04 |

- **Verified Observation from `top20_indegree.csv`:** Even within the Top-20 In-Degree list, raw In-Degree order does **not** match PageRank order: node `537039` ranks #1 in In-Degree (`6,326` links, PageRank `8.9969e-04`), whereas `597621` (`5,354` links, `9.2258e-04`), `41909` (`4,219` links, `9.1561e-04`), and `163075` (`4,731` links, `9.1303e-04`) achieve higher PageRank because PageRank weights incoming links by the citing page's rank divided by its out-degree.

- **Top Out-Degree Hub (`output/summary/top20_outdegree.csv`):** Highest out-degree page is node `506742` with `456` outgoing links.

### Q2. How many pages have no outgoing links?
- **Verified Pig Result (`output/summary/degree_distribution.csv`, `degree=0` bin):** **136,259** pages have `out_degree = 0` out of **875,713** total pages (**15.5598%**). *(Hive `dangling_summary.json` confirmation pending from Member 3.)*
- **Algorithmic Impact:** Without redistributing this dangling mass (`d * danglingMass / N`) on every MapReduce iteration, ~15.56% of graph probability mass would leak per step.

### Q3. What does the degree distribution look like?
- **Heavy-Tailed / Power-Law Distribution (`output/summary/degree_distribution.csv`):** Across **875,713** nodes and **5,105,039** edges (`706` degree bins): **161,168** nodes (18.40%) have `in_degree = 0`, **286,895** nodes (32.76%) have `in_degree = 1`, while the maximum in-degree reaches **6,326** (node `537039`) and maximum out-degree reaches **456** (node `506742`).

![SNAP web-Google Degree Distribution Log-Log](../viz/charts/01_degree_distribution_loglog.png)

### Q4. How quickly does PageRank settle (change per iteration)?
- **Status:** *[Pending `output/summary/convergence.csv` and `viz/charts/02_pagerank_convergence.png` from Member 1's cluster PageRank run.]*

### Q5. 10,000-Node Sample: MapReduce vs Python `networkx` Comparison
- **Status:** *[Pending `output/summary/networkx_validation.json` and `viz/charts/05_networkx_validation.png` from Member 3.]*

## 6. Scale Test (10K Sample vs Full Dataset)
- **Status:** *[Pending `output/summary/scale_benchmark.json` and `viz/charts/04_scale_benchmark.png` from Member 3.]*
