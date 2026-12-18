<div align="center">

# Web Page Ranking (PageRank) Using Big Data Technologies

**Problem Statement P8 — Big Data Analytics End-Semester Project**  
*Department of Computer Engineering, MIT Academy of Engineering*

[![Java](https://img.shields.io/badge/Java-8-007396?style=for-the-badge&logo=openjdk&logoColor=white)](https://adoptium.net/)
[![Apache Hadoop](https://img.shields.io/badge/Apache%20Hadoop-3.2.1-66CCFF?style=for-the-badge&logo=apachehadoop&logoColor=black)](https://hadoop.apache.org/)
[![Apache Pig](https://img.shields.io/badge/Apache%20Pig-0.17.0-E17055?style=for-the-badge&logo=apache&logoColor=white)](https://pig.apache.org/)
[![Apache Hive](https://img.shields.io/badge/Apache%20Hive-2.3.2-FDEE21?style=for-the-badge&logo=apachehive&logoColor=black)](https://hive.apache.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.10-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![NetworkX](https://img.shields.io/badge/NetworkX-3.1+-4B8BBE?style=for-the-badge&logo=python&logoColor=white)](https://networkx.org/)

</div>

---

## Project Overview

Distributed **PageRank** (`d = 0.85`, 10 iterations) and graph degree analytics on the **Stanford SNAP `web-Google`** directed hyperlink graph (**875,713 pages**, **5,105,039 directed edges**) and a **10,000-node induced BFS sample** (**67,666 edges**).

| Role | Name | PRN | Core Modules |
|---|---|---|---|
| **Project Guide** | Mrs. Suvidha Shah | — | Faculty Mentor |
| **Member 1** | Abhay Avinash Bhise | `202402040016` | Docker Cluster, Java MapReduce (`DegreeCountDriver`, `PageRankDriver`), Integration |
| **Member 2** | Vedant Kishor Ingle | `202402040031` | SNAP Data Preparation, HDFS (`fsck`, `setrep`, `64 MB` block test), Apache Pig |
| **Member 3** | Disha Pandurang Satpute | `202402040019` | Apache Hive (`ORC`, Partitioned Tables, Joins), NetworkX Validation, Scale Tests |
| **Member 4** | Pranita Pramod Joshi | `202402040025` | Matplotlib Charts, Interactive Dashboard (`SlatePulse`), Final PDF Report |

---

## System Architecture & UML Diagrams

### 1. Component & Dataflow Diagram

```mermaid
flowchart LR
    SNAP["SNAP web-Google.txt.gz\n(875,713 Nodes · 5.1M Edges)"] --> PREP["Python Preprocessing\ndownload_and_prepare.py"]
    PREP -->|"Clean TSV + 10K BFS Sample"| HDFS["HDFS Distributed Storage\n/bda/p8/ (NameNode :9870 + 2 DataNodes)"]

    subgraph CLUSTER["Docker Compose Cluster (Hadoop 3.2.1 + YARN :8088)"]
        HDFS <-->|"Read/Write"| MR["Java 8 MapReduce\nDegreeCountDriver & PageRankDriver"]
        HDFS <-->|"Read/Write"| PIG["Apache Pig 0.17\ndegree_analysis.pig (9 Operators)"]
        HDFS <-->|"External + ORC"| HIVE["Apache Hive 2.3.2\np8_analytics.hql (PostgreSQL Metastore)"]
    end

    HDFS --> VAL["Python NetworkX\n10K Validation & Scale Test"]
    HIVE --> OUT["output/summary/\n(8 CSV/JSON Artifacts)"]
    MR --> OUT
    PIG --> OUT
    VAL --> OUT
    OUT --> VIZ["Matplotlib 300-DPI Charts\nSlatePulse Dashboard & PDF Report"]
```

### 2. MapReduce Iterative PageRank Sequence Diagram

```mermaid
sequenceDiagram
    participant HDFS as HDFS (/bda/p8/)
    participant Init as Init & Normalize Jobs
    participant Map as IterMapper (1..10)
    participant Red as IterReducer (1..10)
    participant Sort as SortJob (Descending)

    HDFS->>Init: Raw Edge List (from_node, to_node)
    Init->>HDFS: Adjacency Lists + PR_0 = 1/N
    loop Iterations 1 to 10 (d = 0.85)
        HDFS->>Map: nodeId, rank, adjList
        Map->>Red: "G|oldRank|adjList" & "R|rank/outDeg"
        Red->>Red: Compute PR_new + Dangling Mass/N + L1 Counter
        Red->>HDFS: Updated nodeId, newRank, adjList
    end
    HDFS->>Sort: Final Iter_10 State
    Sort->>HDFS: Sorted Ranks (part-r-00000)
```

---

## Key Verified Results

| Question | Result | Source |
|---|---|---|
| **Q1. Top-20 PageRank vs. In-Degree** | **15 / 20 overlap** (`597621` is #1 PageRank; `537039` is #1 In-Degree with `6,326` links) | `output/summary/top20_pagerank.csv`, `top20_indegree.csv` |
| **Q2. Pages With Zero Out-Links** | **136,259** out of **875,713** nodes (**15.5598%**) | `output/summary/dangling_summary.json` |
| **Q3. Degree Distribution** | Heavy-tailed power-law across **706** bins (log-log plot) | `output/summary/degree_distribution.csv`, `viz/charts/01_degree_distribution_loglog.png` |
| **Q4. Convergence (10 Iterations)** | L1 delta drops **98.72%** (`0.876853786` → `0.011258618`) | `output/summary/convergence.csv` |
| **Q5. 10K NetworkX Validation** | Spearman **ρ = 0.99989**, Pearson **r = 0.999596**, **20/20** Top-20 overlap | `output/summary/networkx_validation.json` |
| **Scale Benchmark** | 10K (`290s`) vs. Full (`567s`) — `75.4x` edges in `1.96x` runtime | `output/summary/scale_benchmark.json` |
| **Hive ORC Compression** | `67.0 MB` text → `30.0 MB` SNAPPY ORC (**55.31% savings**) | `hive/evidence/hive_outputs.txt` |

---

## Setup & Run Instructions

### Prerequisites
- **Docker** & **Docker Compose** (WSL2 Ubuntu / Linux / macOS / Windows)
- **Python 3.10+** (for local chart/report generation and dashboard serving)
- **Java 8+ & Maven** *(optional locally — already preinstalled inside `bda-client`)*

### 1. Start the Hadoop, Pig & Hive Cluster
```bash
docker compose -f infrastructure/docker-compose.yml up -d --build
```
- **HDFS NameNode UI:** http://localhost:9870
- **YARN ResourceManager UI:** http://localhost:8088
- **MapReduce HistoryServer UI:** http://localhost:8188

### 2. Build the Java MapReduce JAR & Run Unit Tests
```bash
docker exec bda-client mvn -f /workspace/mapreduce/pom.xml clean package
```

### 3. Download & Prepare SNAP `web-Google`
```bash
docker exec bda-client python3 /workspace/data/download_and_prepare.py --root /workspace/data --sample-nodes 10000
```

### 4. Run HDFS Verification (`fsck`, Replication, 64 MB Block Size)
```bash
docker exec bda-client bash /workspace/hdfs/setup_hdfs.sh
```

### 5. Run Java MapReduce (10K Sample & Full Dataset)
```bash
docker exec bda-client bash /workspace/scripts/run_member1_mr.sh
```

### 6. Run Apache Pig & Apache Hive
```bash
docker exec bda-client bash /workspace/pig/run_pig_and_export.sh
docker exec bda-client beeline -u jdbc:hive2://hive-server:10000 -f /workspace/hive/p8_analytics.hql
docker exec bda-client bash /workspace/hive/export_hive_outputs.sh
```

### 7. Run NetworkX Validation, Scale Benchmark & Charts
```bash
docker exec bda-client python3 /workspace/validation/networkx_pagerank.py
docker exec bda-client bash /workspace/benchmarks/scale_test.sh
docker exec bda-client python3 /workspace/viz/generate_charts.py
```

### 8. Preview the Interactive Dashboard
```bash
python -m http.server 8000
```
Open **http://localhost:8000/dashboard/** in your browser.

---

## Repository Structure

```text
├── infrastructure/     # Docker Compose cluster (Hadoop 3.2.1, Pig 0.17, Hive 2.3.2)
├── data/               # SNAP web-Google downloader, cleaner & 10K BFS sampler
├── hdfs/               # HDFS setup script & fsck/setrep/blocksize evidence
├── mapreduce/          # Java 8 Maven project (DegreeCountDriver, PageRankDriver, JUnit 5 tests)
├── pig/                # Apache Pig Latin degree analysis & export scripts
├── hive/               # HiveQL DDL/queries (External, Managed, ORC, Partitioned) & Beeline logs
├── validation/         # Python NetworkX 10K ground-truth validator & unit tests
├── benchmarks/         # 10K vs. Full scale benchmark runner
├── viz/                # 300-DPI Matplotlib chart & architecture diagram generators
├── dashboard/          # Interactive 4-view SlatePulse analytics dashboard
├── report/             # Final compiled PDF report & presentation deck
└── output/summary/     # Verified CSV/JSON summary outputs
```
