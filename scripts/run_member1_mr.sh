#!/usr/bin/env bash
set -euo pipefail

# Member 1 Pipeline: Upload data to HDFS, run Java MapReduce (degrees + 10-iter PageRank)
# on 10K sample and full web-Google, and export convergence.csv + top20_pagerank.csv.

JAR="/workspace/mapreduce/target/pagerank-mr-1.0.0.jar"
mkdir -p /workspace/mapreduce/evidence /workspace/output/summary /workspace/output/raw/pagerank_sample_final /workspace/output/raw/pagerank_full_final /workspace/output/raw/degrees_full

echo "=== 1. Wait for HDFS SafeMode & ensure directories ==="
hdfs dfsadmin -safemode wait
hdfs dfs -mkdir -p /bda/p8/raw/full /bda/p8/raw/sample /bda/p8/output
hdfs dfs -put -f /workspace/data/sample/web-Google-10k.txt /bda/p8/raw/sample/web-Google-10k.txt
hdfs dfs -put -f /workspace/data/processed/web-Google.txt /bda/p8/raw/full/web-Google.txt

echo "=== 2. Clean previous MapReduce outputs ==="
hdfs dfs -rm -r -f /bda/p8/output/degrees_sample /bda/p8/output/pagerank_sample \
  /bda/p8/output/degrees_full /bda/p8/output/pagerank_full >/dev/null 2>&1 || true

LOG_FILE="/workspace/mapreduce/evidence/mr_counters_and_logs.txt"
: > "$LOG_FILE"

echo "=== 3. Run 10K Sample Degrees & PageRank (10 iterations) ===" | tee -a "$LOG_FILE"
hadoop jar "$JAR" degrees /bda/p8/raw/sample/web-Google-10k.txt /bda/p8/output/degrees_sample 2>&1 | tee -a "$LOG_FILE"
hadoop jar "$JAR" pagerank /bda/p8/raw/sample/web-Google-10k.txt /bda/p8/output/pagerank_sample 10 2>&1 | tee -a "$LOG_FILE"

echo "=== 4. Run Full web-Google Degrees & PageRank (10 iterations) ===" | tee -a "$LOG_FILE"
hadoop jar "$JAR" degrees /bda/p8/raw/full/web-Google.txt /bda/p8/output/degrees_full 2>&1 | tee -a "$LOG_FILE"
hadoop jar "$JAR" pagerank /bda/p8/raw/full/web-Google.txt /bda/p8/output/pagerank_full 10 2>&1 | tee /workspace/mapreduce/evidence/pr_full_stdout.txt | tee -a "$LOG_FILE"

echo "=== 5. Export convergence.csv ==="
grep -E '^(iteration,l1_delta|[0-9]+,[0-9]+\.[0-9]+,[0-9]+\.[0-9]+,[0-9]+\.[0-9]+)' \
  /workspace/mapreduce/evidence/pr_full_stdout.txt > /workspace/output/summary/convergence.csv

echo "=== 6. Pull final outputs & export top20_pagerank.csv ==="
rm -f /workspace/output/raw/pagerank_sample_final/part-* \
      /workspace/output/raw/pagerank_full_final/part-* \
      /workspace/output/raw/degrees_full/part-*
hdfs dfs -get /bda/p8/output/pagerank_sample/final/part-* /workspace/output/raw/pagerank_sample_final/
hdfs dfs -get /bda/p8/output/pagerank_full/final/part-* /workspace/output/raw/pagerank_full_final/
hdfs dfs -get /bda/p8/output/degrees_full/part-* /workspace/output/raw/degrees_full/

python3 - <<'PY'
import csv, glob
from pathlib import Path

deg = {}
for p in sorted(glob.glob("/workspace/output/raw/degrees_full/part-*")):
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            nid, ind, outd = s.split("\t")
            deg[nid] = (int(ind), int(outd))

top20 = []
for p in sorted(glob.glob("/workspace/output/raw/pagerank_full_final/part-*")):
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            nid, pr = s.split("\t")
            ind, outd = deg.get(nid, (0, 0))
            top20.append((nid, float(pr), ind, outd))
            if len(top20) >= 20:
                break
    if len(top20) >= 20:
        break

out_csv = Path("/workspace/output/summary/top20_pagerank.csv")
with open(out_csv, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["node_id", "pagerank", "in_degree", "out_degree"])
    for row in top20:
        w.writerow(row)
print(f"[export] Wrote {len(top20)} rows -> {out_csv}")
PY

echo "=== Member 1 MapReduce Pipeline Complete ==="
