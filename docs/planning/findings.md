# Findings & Technical Discoveries — BDA P8

## Exam & Problem Statement P8 Requirements
- **Branch Rule (CE):** Java MapReduce required (at least 2 jobs, with ≥1 Combiner and ≥1 Partitioner or Counters).
- **HDFS:** ≥3 directories, `fsck` output, replication factor change, non-default block size.
- **Pig:** ≥6 operators (`LOAD`, `FILTER`, `FOREACH`, `GROUP`, `JOIN`, `ORDER`, `LIMIT`, `DISTINCT`, `UNION`, `SPLIT`) + 1 UDF or built-in function set.
- **Hive:** ≥1 External table, ≥1 Managed table, ≥1 Partitioned table, ≥1 ORC or Parquet table, and a JOIN with `GROUP BY` and aggregation.
- **P8 Specifics:**
  - Strip `#` comment lines from `web-Google.txt`.
  - MapReduce (a): In-degree & Out-degree of every page.
  - MapReduce (b): PageRank with damping factor `0.85`, 5–10 iterations (1 MR job per iteration).
  - Pig: Top 20 pages by in-degree and out-degree, plus degree distribution.
  - Hive: Load edge list, compute same degrees, find pages with no outgoing links (dangling nodes).
  - Charts: ≥3 charts (log scale for degree distribution) sourced from Hive/Pig outputs.
  - Scale Test: Run on 10K sample and full data; record time and counters.
  - 5 Questions:
    1. Which 20 pages have the highest PageRank? Are they the same as top in-degree pages?
    2. How many pages have no outgoing links?
    3. What does the degree distribution look like?
    4. How quickly does PageRank settle (change per iteration)?
    5. Run PageRank on a 10,000-node sample and compare with Python `networkx`.

## Key Algorithmic Findings (PageRank on Directed Web Graphs)
- **Dangling Nodes (0 out-degree):** `web-Google` contains sink/dangling nodes that have incoming links (`in_degree > 0`) but no outgoing links (`out_degree == 0`). If dangling mass is not redistributed uniformly (`d * (danglingMass / N)`), total PageRank sum decays below `1.0` on every iteration and diverges from `networkx.pagerank`.
- **Total Node Count `N`:** `N` must include both source nodes and target-only (dangling) nodes so `sum(PR) == 1.0` and matches `networkx`.
- **Convergence Metric:** Track `sum(|PR_new(v) - PR_old(v)|)` (L1 norm) using a Hadoop Counter scaled by `10^9` (since Hadoop counters are `long`).
