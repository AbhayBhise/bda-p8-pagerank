# BDA End-Semester Project (P8): Web Page Ranking (PageRank)

**Dataset:** SNAP `web-Google` (`https://snap.stanford.edu/data/web-Google.html`) + 10,000-node induced BFS sample  
**Stack:** Docker Compose (Hadoop 3.2.1 HDFS + YARN, Apache Pig 0.17, Apache Hive 2.3.2, Java 8 MapReduce, Python NetworkX + Matplotlib, Stitch Analytics Dashboard)

---

## Team Ownership (4 Members)

| Member | Role | Owned Directories | Key Deliverables |
|--------|------|-------------------|------------------|
| **Member 1 (Tech Lead)** | Architecture, Java MapReduce & Integration | `infrastructure/`, `mapreduce/`, `scripts/`, `docs/` | Docker cluster, `DegreeCountDriver` (Combiner+Partitioner+Counters), `PageRankDriver` (d=0.85, dangling mass redistribution), `DECISION_LOG.md`, `run_pipeline.sh` |
| **Member 2 (Data Eng)** | Data Prep, HDFS & Apache Pig | `data/`, `hdfs/`, `pig/` | `download_and_prepare.py`, HDFS `fsck` + `setrep` + `64MB` block size evidence, `degree_analysis.pig` (9 operators + built-ins) |
| **Member 3 (DW & Val)** | Apache Hive, NetworkX & Scale Tests | `hive/`, `validation/`, `benchmarks/` | `p8_analytics.hql` (External, Managed, Partitioned, ORC, Joins), `networkx_pagerank.py` 10K validation, `scale_test.sh` |
| **Member 4 (Viz & UI)** | Charts, Stitch Dashboard & Report | `viz/`, `dashboard/`, `report/` | 5 Matplotlib charts (log-log degree dist, convergence, top-20, scale), Stitch interactive dashboard, final PDF report |

---

## Quick Start (Reproducible Docker Cluster)

1. **Start Hadoop + Pig + Hive Cluster:**
   ```bash
   docker compose -f infrastructure/docker-compose.yml up -d --build
   ```
   - HDFS NameNode UI: `http://localhost:9870`
   - YARN ResourceManager UI: `http://localhost:8088`
   - MapReduce HistoryServer UI: `http://localhost:8188`

2. **Run End-to-End Pipeline:**
   ```bash
   docker exec -it bda-client bash /workspace/scripts/run_pipeline.sh
   ```

3. **Run Java MapReduce Unit Tests Locally (without Docker):**
   ```bash
   mvn -f mapreduce/pom.xml test
   ```

---

## Documentation & Governance
- **Decision Log (Every Architectural & Code Decision):** [`docs/DECISION_LOG.md`](docs/DECISION_LOG.md)
- **Interface Contracts (HDFS Paths & Schemas):** [`docs/INTERFACE_CONTRACTS.md`](docs/INTERFACE_CONTRACTS.md)
- **GSD Planning Files:** [`docs/planning/task_plan.md`](docs/planning/task_plan.md), [`docs/planning/findings.md`](docs/planning/findings.md), [`docs/planning/progress.md`](docs/planning/progress.md)
- **Teammate AI-Agent Prompts:** [`teammate-prompts/`](teammate-prompts/)
