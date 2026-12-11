# Interface Contracts & Shared Schemas (BDA P8)

> **Rule:** No teammate may change an HDFS path, delimiter, or column schema without updating this document and logging a `DEC-xxx` entry in `docs/DECISION_LOG.md`.

---

## 1. HDFS Directory Layout

| HDFS Path | Owner | Purpose | Format |
|-----------|-------|---------|--------|
| `/bda/p8/raw/full/web-Google.txt` | Member 2 | Full edge list (`#` comments stripped) | TSV: `from_node \t to_node` |
| `/bda/p8/raw/sample/web-Google-10k.txt` | Member 2 | 10,000-node induced BFS sample | TSV: `from_node \t to_node` |
| `/bda/p8/output/degrees_full` | Member 1 | MapReduce Job 1 output (full) | TSV: `node_id \t in_degree \t out_degree` |
| `/bda/p8/output/degrees_sample` | Member 1 | MapReduce Job 1 output (10K sample) | TSV: `node_id \t in_degree \t out_degree` |
| `/bda/p8/output/pagerank_full/iter_N` | Member 1 | MapReduce Job 2 per-iteration state | TSV: `node_id \t rank \t adj_list` |
| `/bda/p8/output/pagerank_full/final` | Member 1 | Final sorted PageRank (full) | TSV: `node_id \t pagerank` |
| `/bda/p8/output/pagerank_sample/final` | Member 1 | Final sorted PageRank (10K sample) | TSV: `node_id \t pagerank` |
| `/bda/p8/pig/top20_in_degree` | Member 2 | Pig Top 20 by in-degree | TSV: `node_id \t in_degree` |
| `/bda/p8/pig/top20_out_degree` | Member 2 | Pig Top 20 by out-degree | TSV: `node_id \t out_degree` |
| `/bda/p8/pig/degree_dist` | Member 2 | Pig degree distribution | TSV: `degree \t in_node_count \t out_node_count` |
| `/bda/p8/hive/warehouse/` | Member 3 | Hive managed, partitioned & ORC tables | ORC / Text |

---

## 2. Local Export Contract (`output/summary/`)

All downstream consumers (`validation/`, `viz/`, `dashboard/`, `report/`) read from `output/summary/`:

| File | Producer | Consumer | Schema |
|------|----------|----------|--------|
| `output/summary/top20_pagerank.csv` | Member 1 / 3 | Member 4 (`viz/`, `dashboard/`) | `node_id,pagerank,in_degree,out_degree` |
| `output/summary/top20_indegree.csv` | Member 2 / 3 | Member 4 | `node_id,in_degree,out_degree,pagerank` |
| `output/summary/top20_outdegree.csv` | Member 2 | Member 4 | `node_id,out_degree` |
| `output/summary/degree_distribution.csv` | Member 2 / 3 | Member 4 | `degree,in_count,out_count` |
| `output/summary/convergence.csv` | Member 1 | Member 4 | `iteration,l1_delta,dangling_mass,duration_sec` |
| `output/summary/dangling_summary.json` | Member 3 | Member 4 | `{"total_nodes": int, "dangling_nodes": int, "dangling_pct": float}` |
| `output/summary/networkx_validation.json` | Member 3 | Member 4 | `{"spearman_rho": float, "pearson_r": float, "l1_error": float, "top20_overlap": int, "nodes": [...]}` |
| `output/summary/scale_benchmark.json` | Member 3 | Member 4 | `{"sample": {...}, "full": {...}}` |
