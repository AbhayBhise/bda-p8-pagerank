# BDA End-Semester Project Report — Problem P8: Web Page Ranking (PageRank)

**Group Members (4):**
1. **Member 1 (Tech Lead):** Architecture, Docker Cluster, Java MapReduce (`DegreeCountDriver`, `PageRankDriver`), Pipeline Integration
2. **Member 2 (Data Eng):** Data Preparation (`web-Google`), HDFS Operations (`fsck`, Replication, Block Size), Apache Pig
3. **Member 3 (DW & Validation):** Apache Hive (External, Managed, Partitioned, ORC, Joins), NetworkX 10K Validation, Scale Benchmarks
4. **Member 4 (Viz & UI):** Matplotlib Report Charts, Stitch Interactive Analytics Dashboard, Final Report

---

## 1. Dataset Citation & Preprocessing
- **Source:** Stanford Network Analysis Project (SNAP) — `web-Google` (`https://snap.stanford.edu/data/web-Google.html`), Leskovec et al. (2009).
- **Preprocessing:** Removed `#` comment header lines and generated a deterministic 10,000-node induced BFS subgraph (`web-Google-10k.txt`).

## 2. HDFS Setup & Verification
- *(Insert screenshots of `hdfs dfs -mkdir`, `hdfs dfs -setrep`, `hdfs dfs -D dfs.blocksize=67108864`, and `hdfs fsck /bda/p8/raw -files -blocks -locations`)*

## 3. Java MapReduce (Degrees & Iterative PageRank)
- *(Insert Job 1 & Job 2 YARN/HistoryServer screenshots and Hadoop Counter tables)*

## 4. Apache Pig & Apache Hive Analytics
- *(Insert Pig execution summary and Hive Beeline query outputs)*

## 5. Answers to P8 Questions (Backed by Hive/Pig/MapReduce Outputs)
1. **Which 20 pages have the highest PageRank? Are they the same as the top in-degree pages?**
   - *(Insert comparison table from `output/summary/top20_pagerank.csv` vs `top20_indegree.csv` and explain why high in-degree from low-rank pages differs from high-rank backlinks.)*
2. **How many pages have no outgoing links?**
   - *(Insert Hive Q2 output: `dangling_nodes` count and percentage.)*
3. **What does the degree distribution look like?**
   - *(Embed `viz/charts/01_degree_distribution_loglog.png` and explain the power-law / heavy-tailed distribution.)*
4. **How quickly does PageRank settle (change per iteration)?**
   - *(Embed `viz/charts/02_pagerank_convergence.png` and table of L1 delta across iterations 1–10.)*
5. **10,000-Node Sample: MapReduce vs Python `networkx` Comparison**
   - *(Insert `output/summary/networkx_validation.json` metrics: Spearman rho, Pearson r, L1 error, Top-20 overlap.)*

## 6. Scale Test (10K Sample vs Full Dataset)
- *(Embed `viz/charts/04_scale_benchmark.png` and counter comparison table.)*
