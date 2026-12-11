#!/usr/bin/env bash
set -euo pipefail

# Scale Test Runner (Member 3)
# Compares DegreeCount + PageRank (10 iterations) on 10K sample vs full web-Google dataset.

JAR="/workspace/mapreduce/target/pagerank-mr-1.0.0.jar"
OUT_JSON="/workspace/output/summary/scale_benchmark.json"
mkdir -p /workspace/output/summary

run_timed() {
  local label="$1"
  local input_hdfs="$2"
  local deg_out="$3"
  local pr_out="$4"

  hdfs dfs -rm -r -f "$deg_out" "$pr_out" >/dev/null 2>&1 || true

  local t0 t1 t2
  t0=$(date +%s)
  hadoop jar "$JAR" degrees "$input_hdfs" "$deg_out"
  t1=$(date +%s)
  hadoop jar "$JAR" pagerank "$input_hdfs" "$pr_out" 10
  t2=$(date +%s)

  echo "$((t1 - t0)) $((t2 - t1))"
}

echo "=== Running 10K Sample Benchmark ==="
read -r sample_deg_s sample_pr_s <<< "$(run_timed sample /bda/p8/raw/sample/web-Google-10k.txt /bda/p8/output/degrees_sample /bda/p8/output/pagerank_sample)"

echo "=== Running Full Dataset Benchmark ==="
read -r full_deg_s full_pr_s <<< "$(run_timed full /bda/p8/raw/full/web-Google.txt /bda/p8/output/degrees_full /bda/p8/output/pagerank_full)"

cat <<EOF > "$OUT_JSON"
{
  "sample_10k": {
    "degree_job_sec": ${sample_deg_s},
    "pagerank_10iter_sec": ${sample_pr_s},
    "total_sec": $((sample_deg_s + sample_pr_s))
  },
  "full_web_google": {
    "degree_job_sec": ${full_deg_s},
    "pagerank_10iter_sec": ${full_pr_s},
    "total_sec": $((full_deg_s + full_pr_s))
  }
}
EOF

echo "[benchmark] Saved scale benchmark -> $OUT_JSON"
