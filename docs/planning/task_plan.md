# Task Plan — BDA P8: Web Page Ranking (PageRank)

**Project:** BDA End-Semester Project Exam (Problem Statement P8)
**Dataset:** SNAP `web-Google` (`web-Google.txt.gz`, ~875,713 nodes, ~5,105,039 edges) + 10,000-node sample
**Team Size:** 4 Members (CE / Computer & Allied Branch)
**Target:** Bug-free, industry-grade, reproducible Hadoop (HDFS + Java MapReduce) + Pig + Hive + NetworkX + Matplotlib + Stitch Dashboard pipeline.

---

## Phases & Status

| Phase | Description | Owner | Status |
|-------|-------------|-------|--------|
| Phase 0 | Requirements Confirmation, Architecture & GSD Planning Docs | Member 1 (Tech Lead) | `in_progress` |
| Phase 1 | Docker Compose Cluster (Hadoop 3.x + HDFS + YARN + Hive + Pig) | Member 1 (Tech Lead) | `pending` |
| Phase 2 | Data Acquisition, Preprocessing & 10K Sample Generation | Member 2 (Data Eng) | `pending` |
| Phase 3 | HDFS Operations (`fsck`, replication change, non-default block size) | Member 2 (Data Eng) | `pending` |
| Phase 4 | Java MapReduce (Job 1: Degrees w/ Combiner+Counters; Job 2: PageRank) | Member 1 (Tech Lead) | `pending` |
| Phase 5 | Apache Pig Analytics (≥6 operators + UDF, Top-20 & Degree Dist.) | Member 2 (Data Eng) | `pending` |
| Phase 6 | Apache Hive Warehouse (External, Managed, Partitioned, ORC, Joins) | Member 3 (DW & Val) | `pending` |
| Phase 7 | Scale Testing & Python NetworkX 10K Validation | Member 3 (DW & Val) | `pending` |
| Phase 8 | Matplotlib Charts & Stitch Interactive Analytics Dashboard | Member 4 (Viz & UI) | `pending` |
| Phase 9 | Final PDF Report, Screenshots & Teammate AI-Agent Handoff | All / Member 4 + 1 | `pending` |

---

## Team Module Ownership (Zero-Conflict Boundaries)

1. **Member 1 (You — Tech Lead / Core Compute & Integration)**
   - Owns: `infrastructure/`, `mapreduce/`, `scripts/`, `docs/`, `.github/`
   - Deliverables: Reproducible Docker Hadoop+Pig+Hive cluster, Java Maven MapReduce jobs (DegreeCount + Iterative PageRank with dangling node handling, Combiner, Partitioner, Counters, JUnit 5 tests), end-to-end pipeline script, Decision Log, and Teammate Prompt Pack.
2. **Member 2 (Data Engineering — HDFS & Apache Pig)**
   - Owns: `data/`, `hdfs/`, `pig/`
   - Deliverables: SNAP `web-Google` download & `#` comment-stripping script, deterministic 10K-node BFS sample generator, HDFS directory/fsck/replication/block-size execution & evidence, Pig scripts (`>=6` operators + UDF) for Top-20 in/out-degree and degree distribution.
3. **Member 3 (Data Warehousing & Validation — Hive, Scale Tests & NetworkX)**
   - Owns: `hive/`, `validation/`, `benchmarks/`
   - Deliverables: Hive DDL & HQL (External, Managed, Partitioned, ORC/Parquet, JOIN+GROUP BY, dangling nodes query), `networkx` 10K-node PageRank validation & Spearman/L1 comparison, 10K vs Full scale test timing & counter benchmarks.
4. **Member 4 (Visualization, Stitch Dashboard & Final Report)**
   - Owns: `viz/`, `dashboard/`, `report/`
   - Deliverables: 5 publication-grade Matplotlib charts (log-log degree dist, convergence curve, PageRank vs In-Degree, NetworkX validation, scale test), Stitch-designed interactive Analytics Dashboard, and final PDF report answering all 5 P8 questions.

---

## Errors Encountered
| Error | Attempt | Resolution |
|-------|---------|------------|
| (None yet) | - | - |
