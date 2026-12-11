# Progress Log — BDA P8

## Session 1 (2026-12-11)
- Extracted and verified P8 problem statement and general exam rubric from `BDA End Semester Problem Statements.docx`.
- Confirmed all 5 core project decisions with the user (zero assumptions):
  1. User role: Tech Lead / Architecture, Java MapReduce (PageRank + Degrees) & Repo Integration.
  2. Branch: CE (Java MapReduce with Combiner + Partitioner + Counters).
  3. Runtime: Docker Compose (Hadoop + HDFS + Pig + Hive + Python).
  4. Visualization: Matplotlib report charts + Stitch-designed interactive Analytics Dashboard.
  5. Dataset: SNAP `web-Google` (full) + 10K-node sample.
- Created planning files (`task_plan.md`, `findings.md`, `progress.md`) and `DECISION_LOG.md`.
- Created `infrastructure/` (Docker Compose Hadoop 3.2.1 + HDFS + YARN + Hive 2.3.2 + Pig 0.17 + Python client).
- Implemented Java MapReduce (`DegreeCountDriver` + `PageRankDriver` + `NodeHashPartitioner` + `PageRankAndDegreeTest`).
- Created Member 2 (`data/`, `hdfs/`, `pig/`), Member 3 (`hive/`, `validation/`, `benchmarks/`), and Member 4 (`viz/`, `dashboard/`, `report/`) modules.
- Generated Stitch project (`projects/1767803341218736780`) and SlatePulse dashboard screen (`38ea1a9f3d46404f93ec4365cf8c81b9`).
- Created teammate AI-agent prompts in `teammate-prompts/`.
