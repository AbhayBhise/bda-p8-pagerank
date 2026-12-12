#!/usr/bin/env bash
set -euo pipefail

# Run Apache Pig Degree Analysis on both 10K sample and full web-Google dataset,
# populate contract HDFS paths under /bda/p8/pig/, and export CSVs to output/summary/.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
SUMMARY_DIR="${WORKSPACE_DIR}/output/summary"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "${TMP_DIR}"' EXIT

mkdir -p "${SUMMARY_DIR}"

pig_options=(-x mapreduce -F)
if [[ -n ${PIG_PROPERTIES_FILE:-} ]]; then
  pig_options+=(-P "${PIG_PROPERTIES_FILE}")
fi

echo "=== 1. Running Pig Degree Analysis on 10K Sample ==="
pig "${pig_options[@]}" \
  -param INPUT_PATH=/bda/p8/raw/sample/web-Google-10k.txt \
  -param OUT_DIR=/bda/p8/pig/sample \
  "${SCRIPT_DIR}/degree_analysis.pig"

echo "=== 2. Running Pig Degree Analysis on Full web-Google ==="
pig "${pig_options[@]}" \
  -param INPUT_PATH=/bda/p8/raw/full/web-Google.txt \
  -param OUT_DIR=/bda/p8/pig/full \
  "${SCRIPT_DIR}/degree_analysis.pig"

echo "=== 3. Syncing HDFS contract paths under /bda/p8/pig/ ==="
for sub in top20_in_degree top20_out_degree degree_dist; do
  hdfs dfs -rm -r -f "/bda/p8/pig/${sub}" >/dev/null 2>&1 || true
  hdfs dfs -cp "/bda/p8/pig/full/${sub}" "/bda/p8/pig/${sub}"
done

echo "=== 4. Exporting Pig outputs to ${SUMMARY_DIR} ==="
hdfs dfs -getmerge /bda/p8/pig/full/top20_in_degree_full "${TMP_DIR}/top20_in_full.tsv"
hdfs dfs -getmerge /bda/p8/pig/full/top20_out_degree "${TMP_DIR}/top20_out.tsv"
hdfs dfs -getmerge /bda/p8/pig/full/degree_dist "${TMP_DIR}/degree_dist.tsv"

# Check if MapReduce PageRank final output already exists to enrich top20_indegree.csv
PR_TSV="${TMP_DIR}/pagerank_full.tsv"
if hdfs dfs -test -d /bda/p8/output/pagerank_full/final >/dev/null 2>&1; then
  hdfs dfs -getmerge /bda/p8/output/pagerank_full/final "${PR_TSV}"
else
  : > "${PR_TSV}"
fi

python3 - "${TMP_DIR}" "${SUMMARY_DIR}" <<'PYEOF'
import csv
import sys
from pathlib import Path

tmp_dir = Path(sys.argv[1])
summary_dir = Path(sys.argv[2])

# Load optional PageRank lookup if available
pr_map: dict[str, str] = {}
pr_path = tmp_dir / "pagerank_full.tsv"
if pr_path.exists() and pr_path.stat().st_size > 0:
    with open(pr_path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            parts = s.split("\t")
            if len(parts) >= 2:
                pr_map[parts[0]] = parts[1]

# 1. output/summary/top20_indegree.csv (node_id,in_degree,out_degree,pagerank)
with open(tmp_dir / "top20_in_full.tsv", "r", encoding="utf-8") as fin, open(
    summary_dir / "top20_indegree.csv", "w", encoding="utf-8", newline=""
) as fout:
    writer = csv.writer(fout)
    writer.writerow(["node_id", "in_degree", "out_degree", "pagerank"])
    for line in fin:
        s = line.strip()
        if not s:
            continue
        node_id, in_deg, out_deg = s.split("\t")[:3]
        writer.writerow([node_id, in_deg, out_deg, pr_map.get(node_id, "")])

# 2. output/summary/top20_outdegree.csv (node_id,out_degree)
with open(tmp_dir / "top20_out.tsv", "r", encoding="utf-8") as fin, open(
    summary_dir / "top20_outdegree.csv", "w", encoding="utf-8", newline=""
) as fout:
    writer = csv.writer(fout)
    writer.writerow(["node_id", "out_degree"])
    for line in fin:
        s = line.strip()
        if not s:
            continue
        node_id, out_deg = s.split("\t")[:2]
        writer.writerow([node_id, out_deg])

# 3. output/summary/degree_distribution.csv (degree,in_count,out_count)
with open(tmp_dir / "degree_dist.tsv", "r", encoding="utf-8") as fin, open(
    summary_dir / "degree_distribution.csv", "w", encoding="utf-8", newline=""
) as fout:
    writer = csv.writer(fout)
    writer.writerow(["degree", "in_count", "out_count"])
    for line in fin:
        s = line.strip()
        if not s:
            continue
        degree, in_cnt, out_cnt = s.split("\t")[:3]
        writer.writerow([degree, in_cnt, out_cnt])

print("[export] Wrote top20_indegree.csv, top20_outdegree.csv, degree_distribution.csv")
PYEOF

echo "=== Pig Analysis & CSV Export Complete ==="
