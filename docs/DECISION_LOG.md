# Architecture & Engineering Decision Log (BDA P8)

> **Purpose:** Every architectural, algorithmic, tooling, and interface decision made in this project is recorded here with its rationale, affected modules, code/output effects, and impact so any teammate (or AI agent) can trace *why* the system works the way it does.

---

## DEC-001: Team Module Partitioning & Zero-Conflict Ownership
- **Date:** 2026-12-11
- **Owner:** Member 1 (Tech Lead) — Confirmed by User
- **Decision Made:** Split the repository into 4 non-overlapping module groups assigned to 4 members:
  - Member 1 (Tech Lead): `infrastructure/`, `mapreduce/`, `scripts/`, `docs/`
  - Member 2 (Data Eng): `data/`, `hdfs/`, `pig/`
  - Member 3 (DW & Validation): `hive/`, `validation/`, `benchmarks/`
  - Member 4 (Viz & UI): `viz/`, `dashboard/`, `report/`
- **Reason / Rationale:** Eliminates Git merge conflicts across 4 parallel contributors and allows each member's AI agent to work autonomously within a bounded directory with explicit interface contracts.
- **Alternatives Considered & Rejected:** Feature-based slicing across shared files (high merge conflict risk under a 7-day deadline).
- **Affected Areas / Files:** Entire repository directory structure, `README.md`, `teammate-prompts/`.
- **Effect on Code & Output:** Standardized HDFS paths (`/bda/p8/...`) and TSV/CSV output schemas serve as the strict contract between modules.
- **Impact & Risk Mitigation:** Zero cross-module file collisions; integration risk mitigated via `scripts/run_pipeline.sh` and shared contract tests.
- **Verification Status:** Approved & Active.

---

## DEC-002: Java MapReduce (CE Branch Compliance) with Combiner, Custom Partitioner & Counters
- **Date:** 2026-12-11
- **Owner:** Member 1 (Tech Lead) — Confirmed by User
- **Decision Made:** Implement both MapReduce jobs in Java (Maven, Hadoop 3.x API) rather than Python Streaming:
  1. `DegreeCountDriver`: Computes `(inDegree, outDegree)` per node using a **Combiner** (`DegreeCombiner`) and **Hadoop Counters** (`EDGES_TOTAL`, `MALFORMED_LINES`, `NODES_TOTAL`, `DANGLING_NODES`).
  2. `PageRankDriver` (Init → Iterate × K → Sort): Computes iterative PageRank (`d = 0.85`) with a **custom `NodeHashPartitioner`**, **dangling-node mass redistribution**, and **scaled L1 convergence delta counter** (`CONVERGENCE_L1_SCALED_1E9`).
- **Reason / Rationale:** CE groups are explicitly required to use Java MapReduce with at least one Combiner and one Partitioner or Counters. Dangling-node mass redistribution is mathematically required so `sum(PR) = 1.0` and matches `networkx.pagerank`.
- **Alternatives Considered & Rejected:** Python Streaming (disallowed for CE); ignoring dangling nodes (causes PageRank sum decay and mismatch with NetworkX on Q5).
- **Affected Areas / Files:** `mapreduce/pom.xml`, `mapreduce/src/main/java/com/bda/p8/...`, `mapreduce/src/test/java/...`.
- **Effect on Code & Output:** Produces clean TSV outputs (`node_id \t in_degree \t out_degree` and `node_id \t pagerank`) consumable directly by Pig, Hive, NetworkX comparator, and Matplotlib/Stitch dashboard.
- **Impact & Risk Mitigation:** `DegreeCombiner` reduces shuffle traffic on 5.1M edges by pre-aggregating `(in, out)` counts on mappers. JUnit 5 unit tests validate math before cluster execution.
- **Verification Status:** Pending implementation & JUnit pass.

---

## DEC-003: Reproducible Docker Compose Cluster (Hadoop 3.x + HDFS + YARN + Hive + Pig)
- **Date:** 2026-12-11
- **Owner:** Member 1 (Tech Lead) — Confirmed by User
- **Decision Made:** Standardize the execution runtime on a Docker Compose stack (`infrastructure/docker-compose.yml`) containing HDFS NameNode, DataNode, YARN ResourceManager, NodeManager, Hive Metastore/Server2, and an edge/client container with Apache Pig, Hadoop CLI, Java, Maven, and Python (`networkx`, `matplotlib`, `pandas`, `scipy`).
- **Reason / Rationale:** Ensures all 4 teammates run the exact same Hadoop/Pig/Hive versions on Windows/macOS/Linux without "works on my machine" dependency drift.
- **Alternatives Considered & Rejected:** Native Windows Hadoop (known `winutils.exe` / Pig / Hive compatibility issues); ad-hoc WSL setups per teammate.
- **Affected Areas / Files:** `infrastructure/docker-compose.yml`, `infrastructure/hadoop.env`, `infrastructure/client/Dockerfile`, `scripts/run_pipeline.sh`.
- **Effect on Code & Output:** All scripts target `hdfs://namenode:9000/bda/p8/...` and `beeline -u jdbc:hive2://hiveserver2:10000`.
- **Impact & Risk Mitigation:** Deterministic, one-command cluster startup (`docker compose up -d`). Memory limits tuned for 8–16 GB laptops.
- **Verification Status:** Pending Docker Compose validation.

---

## DEC-004: Primary Dataset (`web-Google`) + Deterministic 10,000-Node BFS Sample
- **Date:** 2026-12-11
- **Owner:** Member 1 & Member 2 — Confirmed by User
- **Decision Made:** Use SNAP `web-Google.txt.gz` (~875,713 nodes, ~5,105,039 edges) as the full dataset, and generate a deterministic 10,000-node connected induced subgraph (`web-Google-10k.txt`) via BFS from the highest-degree seed node (or fixed seed) for fast iteration, scale testing, and NetworkX comparison.
- **Reason / Rationale:** Confirmed by user. Induced BFS subgraph preserves realistic degree distribution, cycles, and dangling nodes better than random edge sampling, making the 10K vs NetworkX comparison (Q5) meaningful.
- **Alternatives Considered & Rejected:** `web-Stanford` (smaller); naive `head -n` line truncation (breaks graph structure and under-represents out-degrees).
- **Affected Areas / Files:** `data/download_and_prepare.py`, `benchmarks/scale_test.sh`, `validation/networkx_pagerank.py`.
- **Effect on Code & Output:** Both full and 10K datasets share identical `from_node \t to_node` tab-separated format with `#` header lines stripped.
- **Impact & Risk Mitigation:** Fast <30s iteration on 10K sample before running full 5.1M-edge jobs.
- **Verification Status:** Pending script creation.

---

## DEC-005: Dual Visualization Strategy (Matplotlib PDF Charts + Stitch Interactive Dashboard)
- **Date:** 2026-12-11
- **Owner:** Member 4 (Viz & UI) — Confirmed by User
- **Decision Made:** Generate 5 high-DPI Matplotlib charts directly from Hive/Pig outputs for the exam PDF report, AND build an interactive web Analytics Dashboard designed with Stitch (`dashboard/`) that visualizes PageRank Top-20, Degree Distributions (log-log), Iteration Convergence, NetworkX Validation, and Scale Test Benchmarks.
- **Reason / Rationale:** Satisfies the exam's strict "at least 3 charts from Hive/Pig output" rule while delivering an industry-grade interactive demo for viva/presentation.
- **Alternatives Considered & Rejected:** Static Excel charts only.
- **Affected Areas / Files:** `viz/generate_charts.py`, `dashboard/`, `report/`.
- **Effect on Code & Output:** Pipeline exports clean JSON/CSV summary artifacts to `output/summary/` consumed by both `viz/` and `dashboard/`.
- **Impact & Risk Mitigation:** Clean separation between compute and presentation; dashboard works offline from exported JSON/CSV.
- **Verification Status:** Implemented (`viz/generate_charts.py`, `dashboard/index.html`).

---

## DEC-006: Stitch Design System ("SlatePulse") & Screen Artifact
- **Date:** 2026-12-11
- **Owner:** Member 1 & Member 4
- **Decision Made:** Created Stitch project `projects/1767803341218736780` ("BDA P8 PageRank Analytics Dashboard"), generated screen `38ea1a9f3d46404f93ec4365cf8c81b9` using the **SlatePulse** dark-slate enterprise design system (`assets/4bea2ea6a2e840a99d49dffbbff7a00c`, `#0F172A` canvas, `#06B6D4` cyan primary, Inter + JetBrains Mono tabular numerals).
- **Reason / Rationale:** Provides a cohesive, production-grade UI spec and visual reference for Member 4's interactive dashboard.
- **Affected Areas / Files:** `dashboard/index.html`, `teammate-prompts/MEMBER_4_VIZ_STITCH_REPORT.md`.
- **Verification Status:** Generated in StitchMCP.

---

## DEC-007: Hive Warehouse Tuning, Summary Export & Counter-Aware Scale Benchmarking
- **Date:** 2026-12-13
- **Owner:** Member 3 (Data Warehousing & Validation)
- **Decision Made:**
  1. **Hive Storage & Partitioning (`hive/p8_analytics.hql`):** Added `ANALYZE TABLE ... COMPUTE STATISTICS` and `DESCRIBE FORMATTED` on both `edges_managed` (TEXTFILE) and `edges_orc` (ORC + SNAPPY) to capture row/size compression metrics; populated both `dataset_scope='full'` and `dataset_scope='sample'` partitions in `node_degrees_part`; and updated Q3 to compute both `in_count` and `out_count` via `FULL OUTER JOIN` for direct compatibility with `degree_distribution.csv`.
  2. **Automated Summary Export (`hive/export_hive_outputs.sh`):** Added a Beeline + HDFS runner that captures `hive/evidence/hive_outputs.txt` (including `hdfs dfs -du -s -h` ORC vs Text comparison) and exports `top20_pagerank.csv`, `top20_indegree.csv`, `degree_distribution.csv`, and `dangling_summary.json` matching `docs/INTERFACE_CONTRACTS.md`.
  3. **Scale Test Counter Extraction (`benchmarks/scale_test.sh`):** Extended `run_timed` to tee Hadoop job logs to `benchmarks/logs/` and parse `EDGES_TOTAL`, `NODES_TOTAL`, `DANGLING_NODES`, `Map input records`, and `Reduce output records` into `output/summary/scale_benchmark.json` while preserving existing timing keys for `viz/generate_charts.py` and `dashboard/index.html`.
- **Reason / Rationale:** Ensures all exam rubric requirements (ORC vs Text size comparison, multi-partition table, exported CSV/JSON summaries, and Hadoop counters in scale benchmarks) are produced automatically with zero manual post-processing.
- **Affected Areas / Files:** `hive/p8_analytics.hql`, `hive/export_hive_outputs.sh`, `validation/test_networkx_pagerank.py`, `benchmarks/scale_test.sh`, `docs/DECISION_LOG.md`.
- **Verification Status:** `validation/test_networkx_pagerank.py` verified locally via `unittest`; Hive & Hadoop cluster scripts ready for `bda-client` execution.
